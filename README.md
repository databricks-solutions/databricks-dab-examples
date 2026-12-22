# Databricks DAB Examples 

This repository provides a collection of example projects demonstrating various use cases and best practices for 
Declarative Automation Bundles (DABs). Each folder in this repo contains a self-contained project showcasing different aspects 
of DAB functionality and best practices for developer workflow and CI/CD (Continuous Integration / Continuous Deployment).

## Repo Structure

The repository is organized into multiple folders, each representing a distinct project:
- [`flights/flights-simple`](flights/flights-simple):Recommended starting demo, this is a simple end to end project with workflows & DLT, source code (simple library), tests 
- [`flights/flights-advanced`](flights/flights-advanced): Advanced project that adds many more examples of Declarative Automation Bundle features in an end to end project. This is the one the GitHub Action workflows in .github/workflows/ are setup to use.
- [`flights/flights-bundle-template`](flights/flights-bundle-template): Bundle template to deploy a version of `flights-simple` with different options:
  - classic or serverless workflows
  - library packaged as wheel or using relative imports
- [`knowledge-base/dais-2024-dab-mod-orch-template`](knowledge-base/dais-2024-dab-mod-orch-template): Simple template for DAB
- [`knowledge-base/metric-views`](knowledge-base/metric-views): DAB project including dimensional model, Metric Views, and an AI/BI dashboard
- [`knowledge-base/uv_bundle`](knowledge-base/uv_bundle) DAB project that includes uv as a package manager. Also includes unit testing examples with [databricks-connect](https://docs.databricks.com/aws/en/dev-tools/databricks-connect/python)
- [`knowledge-base/startup-signal`](knowledge-base/startup-signal) React + Express SaaS metrics dashboard backed by Lakebase Postgres, designed for one-click Open in Databricks deployment
- [`knowledge-base/first-dataset-onboarding`](knowledge-base/first-dataset-onboarding) Onboarding app that hands a new user a prompt for their coding agent, which turns their data in S3, ADLS, or GCS into a Unity Catalog table
- [`sts-dabs-demo`](sts-dabs-demo) DABs simple project that includes many CICD pipeline definitions


## Getting Started
The structure of each of the folders varies according to the purpose of the project, but will include:
- A `README.md` with specific instructions
- Configuration files (such as a `databricks.yml` file defining the bundle, other YAMLs for resources)
- Source and test code

To use a project in a folder:
- Navigate to the desired folder
- Review the README for instructions
- Examine the configuration and other to understand the bundle structure
- Follow the instructions to deploy and test the bundle


## Installation

The installation of the Databricks CLI is a pre-requisite for running any of the projects.

1. Install the Databricks CLI from https://docs.databricks.com/dev-tools/cli/databricks-cli.html

2. Authenticate to your Databricks workspace:
    ```
    $ databricks configure
    ```

3. Optionally, install developer tools such as the Databricks extension for Visual Studio Code from
   https://docs.databricks.com/dev-tools/vscode-ext.html. For PyCharm professional, you may use 
   https://www.jetbrains.com/help/pycharm/databricks.html#connect-via-databricks-cli. Or read the "getting started" 
   [documentation](https://docs.databricks.com/en/dev-tools/databricks-connect/python/index.html) for
   **Databricks Connect** for instructions on running the included Python code from a different IDE.


## Docs & Resources
- [Declarative Automation Bundles Documentation](https://docs.databricks.com/dev-tools/bundles/index.html)
- [Databricks CLI Documentation](https://docs.databricks.com/dev-tools/cli/databricks-cli.html)
- [Databricks Connect Documentation](https://docs.databricks.com/en/dev-tools/databricks-connect/python/index.html)


## Project support
Please note the code in this project is provided for your exploration only, and are not formally supported by Databricks with Service Level Agreements (SLAs). They are provided AS-IS and we do not make any guarantees of any kind. Please do not submit a support ticket relating to any issues arising from the use of these projects. The source in this project is provided subject to the Databricks License. All included or referenced third party libraries are subject to the licenses set forth below.

Any issues discovered through the use of this project should be filed as GitHub Issues on the Repo. They will be reviewed as time permits, but there are no formal SLAs for support.