<!-- learn-with-phoebe hub banner -->
> ### 📚 Part of [**Learn with Phoebe**](https://phoebefu6.github.io/learn-with-phoebe/)
> The shelf of 266 free, hands-on courses on AI, data, and the craft around them. **[Browse every course ↗](https://phoebefu6.github.io/learn-with-phoebe/)**
<!-- /learn-with-phoebe hub banner -->

# ML Engineering on SageMaker with Phoebe

Six sessions and one AWS lab about the work around a model. Honest training data, spare machines, a check before go-live, three ways
to run a model, and what to do when people act on its answers. A Python drill in each session. By Phoebe Fu.

- `index.html` - landing page and knowledge map
- `courses/01..06` - the sessions; session 6 has a 60-minute live build
- `courses/aws-lab.html` - the lab guide, after session 6
- `starter/session-01..06` - the drills: `drill.py` to fill in, `test_drill.py`, `solution.py` and data. Standard library only
- `lab/` - a CloudFormation template, a data maker and one program for all steps. It needs only Python 3 and the AWS CLI

Run a drill: `cd starter/session-01 && python3 -m unittest -v`. Run the tests against the worked answer:
`DRILL=solution python3 -m unittest -v`.

Brackenhall Clinics is constructed for teaching. No real patient data, and nothing here is medical advice. AWS facts were read on AWS's
own pages in December 2026 and change often. The lab creates resources in your AWS account and probably costs less than $1: read the
files in `lab/` first, and remove everything when you finish. Its training was tested on one Mac with a stand-in for AWS. The lab has
not been run on a real AWS account yet. This is not an AWS product.
