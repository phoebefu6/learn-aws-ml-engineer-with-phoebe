"""The AWS lab. Each step is one command, and it needs only Python 3 and the AWS CLI:

    python3 lab.py train 1          one training on a spare machine. Then the model goes into the registry
    python3 lab.py train 2          the same with other settings
    python3 lab.py versions         all versions and their status
    python3 lab.py approve 2 "why"  allow one version
    python3 lab.py list monday      the approved model answers a whole file (batch)
    python3 lab.py ask              the same model behind a serverless address. Measures two answers
    python3 lab.py watch tuesday    is this morning like the data that the model learned from?
    python3 lab.py remove           delete everything that this file made

Brackenhall Clinics is a constructed example.
"""
import csv
import json
import os
import subprocess
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent
STACK = GROUP = "brackenhall-morning-list"
COLUMNS = ["days_ahead", "missed_before", "moved"]
# AWS's own XGBoost container for US East (N. Virginia). In another region, the number is different.
IMAGE = "683313688378.dkr.ecr.us-east-1.amazonaws.com/sagemaker-xgboost:3.0-5"
SETTINGS = {
    "1": {"max_depth": "1", "eta": "0.1", "num_round": "10"},
    "2": {"max_depth": "3", "eta": "0.1", "num_round": "80"},
}
PAUSE = float(os.environ.get("PAUSE", "20"))


def aws(*words: str, body: dict | None = None):
    """Run one AWS CLI command. `body` is the request as JSON. Print the error of AWS and stop if it fails."""
    command = ["aws", *words, "--region", "us-east-1", "--output", "json"]
    if body:
        command += ["--cli-input-json", json.dumps(body)]
    done = subprocess.run(command, capture_output=True, text=True)
    if done.returncode:
        sys.exit(f"{' '.join(words[:2])} did not work:\n{done.stderr.strip()}")
    return json.loads(done.stdout) if done.stdout.strip().startswith(("{", "[")) else done.stdout


def stack() -> dict:
    found = aws("cloudformation", "describe-stacks", "--stack-name", STACK)["Stacks"][0]["Outputs"]
    return {output["OutputKey"]: output["OutputValue"] for output in found}


def wait(what: str, look, done: set) -> dict:
    """Look again and again until the status is one of `done`. Show each new status with the time."""
    begin, last = time.time(), None
    while True:
        state = look()
        status = next(state[key] for key in ("TrainingJobStatus", "TransformJobStatus", "EndpointStatus") if key in state)
        text = f"{status} / {state['SecondaryStatus']}" if "SecondaryStatus" in state else status
        if text != last:
            print(f"  {time.time() - begin:5.0f} s  {what}: {text}", flush=True)
            last = text
        if status in done:
            return state
        time.sleep(PAUSE)


def train(number: str) -> None:
    box, job = stack(), f"brackenhall-{number}-{int(time.time())}"
    for name in ("train.csv", "check.csv"):
        aws("s3", "cp", str(HERE / "data" / name), f"s3://{box['Bucket']}/{name[:-4]}/{name}")
    channel = lambda name, folder: {
        "ChannelName": name, "ContentType": "text/csv",
        "DataSource": {"S3DataSource": {"S3DataType": "S3Prefix", "S3Uri": f"s3://{box['Bucket']}/{folder}/", "S3DataDistributionType": "FullyReplicated"}}}
    spare = os.environ.get("SPARE", "yes") == "yes"
    request = {
        "TrainingJobName": job, "RoleArn": box["Role"],
        "AlgorithmSpecification": {"TrainingImage": IMAGE, "TrainingInputMode": "File"},
        "HyperParameters": {"objective": "binary:logistic", "eval_metric": "auc", **SETTINGS[number]},
        "InputDataConfig": [channel("train", "train"), channel("validation", "check")],
        "OutputDataConfig": {"S3OutputPath": f"s3://{box['Bucket']}/models/"},
        "ResourceConfig": {"InstanceType": "ml.m5.large", "InstanceCount": 1, "VolumeSizeInGB": 5},
        "EnableManagedSpotTraining": spare,
        "StoppingCondition": {"MaxRuntimeInSeconds": 900, **({"MaxWaitTimeInSeconds": 3600} if spare else {})}}
    if spare:
        request["CheckpointConfig"] = {"S3Uri": f"s3://{box['Bucket']}/saved/{job}/"}
    aws("sagemaker", "create-training-job", body=request)
    state = wait(job, lambda: aws("sagemaker", "describe-training-job", "--training-job-name", job), {"Completed", "Failed", "Stopped"})
    if state["TrainingJobStatus"] != "Completed":
        sys.exit(f"No model. AWS says: {state.get('FailureReason', state.get('SecondaryStatus'))}")
    used, paid = state["TrainingTimeInSeconds"], state["BillableTimeInSeconds"]
    print(f"trained {used} s, paid for {paid} s. Saved: {(1 - paid / used) * 100:.0f}%. Cost: ${paid / 3600 * 0.115:.4f}")
    score = next((m["Value"] for m in state.get("FinalMetricDataList", []) if m["MetricName"] == "validation:auc"), None)
    container = {"Image": IMAGE, "ModelDataUrl": state["ModelArtifacts"]["S3ModelArtifacts"]}
    made = aws("sagemaker", "create-model-package", body={
        "ModelPackageGroupName": GROUP, "ModelApprovalStatus": "PendingManualApproval",
        "ModelPackageDescription": f"settings {number}, auc {score if score is None else round(score, 3)}, job {job}",
        "InferenceSpecification": {"Containers": [container], "SupportedContentTypes": ["text/csv"], "SupportedResponseMIMETypes": ["text/csv"]}})
    print(f"in the registry: version {made['ModelPackageArn'].split('/')[-1]}")


def all_versions() -> list[dict]:
    return aws("sagemaker", "list-model-packages", "--model-package-group-name", GROUP, "--sort-by", "CreationTime", "--sort-order", "Descending")["ModelPackageSummaryList"]


def versions() -> None:
    for one in reversed(all_versions()):
        print(f"version {one['ModelPackageVersion']}: {one['ModelApprovalStatus']:<22} {one.get('ModelPackageDescription', '')}")


def approve(number: str, why: str) -> None:
    arn = next((v["ModelPackageArn"] for v in all_versions() if str(v["ModelPackageVersion"]) == number), None)
    if not arn:
        sys.exit(f"There is no version {number}.")
    aws("sagemaker", "update-model-package", body={"ModelPackageArn": arn, "ModelApprovalStatus": "Approved", "ApprovalDescription": why})
    versions()


def approved_model() -> str:
    """The newest approved version, as a model that SageMaker can run. Without an approved version, stop."""
    good = next((v for v in all_versions() if v["ModelApprovalStatus"] == "Approved"), None)
    if not good:
        sys.exit("No version is approved, so nothing may go live.")
    name = f"brackenhall-v{good['ModelPackageVersion']}"
    if name not in [m["ModelName"] for m in aws("sagemaker", "list-models", "--name-contains", "brackenhall-v")["Models"]]:
        box = aws("sagemaker", "describe-model-package", "--model-package-name", good["ModelPackageArn"])["InferenceSpecification"]["Containers"][0]
        aws("sagemaker", "create-model", body={"ModelName": name, "ExecutionRoleArn": stack()["Role"], "PrimaryContainer": {"Image": box["Image"], "ModelDataUrl": box["ModelDataUrl"]}})
    print("model:", name)
    return name


def morning_list(day: str) -> None:
    model, bucket, job = approved_model(), stack()["Bucket"], f"brackenhall-{day}-{int(time.time())}"
    aws("s3", "cp", str(HERE / "data" / f"{day}.csv"), f"s3://{bucket}/mornings/{day}.csv")
    aws("sagemaker", "create-transform-job", body={
        "TransformJobName": job, "ModelName": model,
        "TransformInput": {"DataSource": {"S3DataSource": {"S3DataType": "S3Prefix", "S3Uri": f"s3://{bucket}/mornings/{day}.csv"}}, "ContentType": "text/csv", "SplitType": "Line"},
        "TransformOutput": {"S3OutputPath": f"s3://{bucket}/lists/", "Accept": "text/csv", "AssembleWith": "Line"},
        "TransformResources": {"InstanceType": "ml.m5.large", "InstanceCount": 1},
        # The first column is the visit. The model must not see it, but the answer needs it.
        "DataProcessing": {"InputFilter": "$[1:]", "JoinSource": "Input", "OutputFilter": "$[0,-1]"}})
    state = wait(job, lambda: aws("sagemaker", "describe-transform-job", "--transform-job-name", job), {"Completed", "Failed", "Stopped"})
    if state["TransformJobStatus"] != "Completed":
        sys.exit(f"No list. AWS says: {state.get('FailureReason')}")
    target = HERE / "data" / f"{day}-list.csv"
    aws("s3", "cp", f"s3://{bucket}/lists/{day}.csv.out", str(target))
    with target.open() as file:
        rows = sorted(((float(score), visit) for visit, score in csv.reader(file)), reverse=True)
    print(f"{len(rows)} visits. Call these five:")
    for score, visit in rows[:5]:
        print(f"  {visit}  {100 * score:.0f} of 100 such patients stay away")


def ask() -> None:
    model = approved_model()
    name = f"{model}-ask"
    there = [e["EndpointName"] for e in aws("sagemaker", "list-endpoints", "--name-contains", name)["Endpoints"]]
    if name not in there:
        aws("sagemaker", "create-endpoint-config", body={"EndpointConfigName": name, "ProductionVariants": [
            {"VariantName": "live", "ModelName": model, "ServerlessConfig": {"MemorySizeInMB": 2048, "MaxConcurrency": 2}}]})
        aws("sagemaker", "create-endpoint", "--endpoint-name", name, "--endpoint-config-name", name)
    state = wait(name, lambda: aws("sagemaker", "describe-endpoint", "--endpoint-name", name), {"InService", "Failed"})
    if state["EndpointStatus"] == "Failed":
        sys.exit(f"No address. AWS says: {state.get('FailureReason')}")
    with tempfile.TemporaryDirectory() as folder:
        question, answer = Path(folder) / "question.csv", Path(folder) / "answer.csv"
        question.write_text("28,2,1")
        for turn in ("first", "second", "third"):
            begin = time.time()
            aws("sagemaker-runtime", "invoke-endpoint", "--endpoint-name", name, "--content-type", "text/csv", "--body", f"fileb://{question}", str(answer))
            print(f"  {turn} answer: {float(answer.read_text().strip()):.2f} after {time.time() - begin:.1f} s")
    print("These times include the start of the AWS CLI, about a second. Wait 20 minutes and ask again.")


def watch(day: str) -> None:
    """For each column: compare the share of each value with the training data. 0 is the same, 1 is completely different."""
    with (HERE / "data/train.csv").open() as file:
        learned = [row[1:] for row in csv.reader(file)]
    with (HERE / "data" / f"{day}.csv").open() as file:
        today = [row[1:] for row in csv.reader(file)]
    worst = 0.0
    for i, column in enumerate(COLUMNS):
        group = (lambda value: int(value) // 7) if column == "days_ahead" else int
        a, b = Counter(group(row[i]) for row in learned), Counter(group(row[i]) for row in today)
        change = sum(abs(a[v] / len(learned) - b[v] / len(today)) for v in {*a, *b}) / 2
        worst = max(worst, change)
        print(f"  {column:<15}{change:.2f}{'   <- look at this' if change > 0.2 else ''}")
    aws("cloudwatch", "put-metric-data", "--namespace", "Brackenhall", "--metric-name", "LargestChange", "--value", f"{worst:.4f}")
    print("Do not send this list to reception." if worst > 0.2 else "This morning looks like the data that the model learned from.")


def remove() -> None:
    mine = lambda items, key: [item[key] for item in items if item[key].startswith("brackenhall-")]
    for name in mine(aws("sagemaker", "list-endpoints", "--name-contains", "brackenhall-")["Endpoints"], "EndpointName"):
        aws("sagemaker", "delete-endpoint", "--endpoint-name", name)
        print("deleted endpoint", name)
    for name in mine(aws("sagemaker", "list-endpoint-configs", "--name-contains", "brackenhall-")["EndpointConfigs"], "EndpointConfigName"):
        aws("sagemaker", "delete-endpoint-config", "--endpoint-config-name", name)
    for name in mine(aws("sagemaker", "list-models", "--name-contains", "brackenhall-")["Models"], "ModelName"):
        aws("sagemaker", "delete-model", "--model-name", name)
        print("deleted model", name)
    for one in all_versions():
        aws("sagemaker", "delete-model-package", "--model-package-name", one["ModelPackageArn"])
        print("deleted version", one["ModelPackageVersion"])
    aws("s3", "rm", f"s3://{stack()['Bucket']}", "--recursive")
    print("emptied the bucket")
    aws("cloudformation", "delete-stack", "--stack-name", STACK)
    aws("cloudformation", "wait", "stack-delete-complete", "--stack-name", STACK)
    print("deleted the stack. The list of old training jobs stays. It costs nothing.")


if __name__ == "__main__":
    steps = {"train": (train, 1), "versions": (versions, 0), "approve": (approve, 2), "list": (morning_list, 1), "ask": (ask, 0), "watch": (watch, 1), "remove": (remove, 0)}
    word, rest = (sys.argv[1] if sys.argv[1:] else ""), sys.argv[2:]
    if word not in steps or len(rest) != steps[word][1] or (word == "train" and rest[0] not in SETTINGS):
        sys.exit(__doc__)
    steps[word][0](*rest)
