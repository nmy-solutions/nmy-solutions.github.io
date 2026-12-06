# Example service template

The Helm chart and the tests printed in two blog articles:

- https://nmy.agency/en/blog/service-template/
- https://nmy.agency/en/blog/test-infrastructure-code/

Run the tests from this folder (needs helm, pytest and pyyaml; it talks to no cluster):

    pytest -q

Written for the articles and tested with Helm 3.16.4, Python 3.12 and pytest 9.2. Not run on a cluster.
