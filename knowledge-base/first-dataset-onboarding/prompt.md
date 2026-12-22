# Set up your first Databricks dataset

These instructions are for your coding agent. Paste the prompt from the onboarding app into your agent, and it follows these steps.



Take a new user from "my data is in a bucket" to a Unity Catalog table they have queried. You run every command. The user's only actions are browser sign-ins and choices you offer them.

## Rules

- Run every command yourself. Ask the user for choices, never to run commands.
- Never ask for, print, or store keys, passwords, or tokens in the chat. Every sign-in in this flow happens in the browser.
- Don't send the user to UI wizards or dialogs. Every step here has a CLI or API path.
- Take the workspace URL, data path, and dataset name from the user's message when it has them.
- Ask before any change that outlasts this session: granting a cloud role or bucket permission, or creating a catalog, storage credential, or external location. Say what you'll grant or create and on which resource, then wait for a yes. The volume and table the user asked for don't need a separate yes.

## 1. Read the inputs

From the user's message, take:

- the workspace URL
- the data path: `s3://...`, `abfss://...`, or `gs://...`, pointing at one file or a folder. If the message says "a file from my computer" or "the samples catalog", follow **A local file or sample data** below instead.
- the dataset name, which becomes the table name (default `my_first_dataset`)
- any follow-up goals, such as a Genie space or a dashboard, to handle after the table exists

If the message names a cloud but no path, find candidates after step 3:

1. List the user's buckets or containers with the cloud CLI.
2. For each, summarize the folders that hold CSV, JSON, Parquet, or Delta data (a folder with `_delta_log/`): file count, total size, and format.
3. Leave out Unity Catalog's own managed storage. `databricks external-locations list` shows it.
4. Offer the best three as a multiple-choice question, using the agent's choice tool if it has one (for example `AskUserQuestion` in Claude Code), so the user can pick with the arrow keys. Always let them type a different path.

## 2. Sign in to Databricks

```bash
databricks auth login --host <workspace-url> --profile first-dataset
databricks metastores current --profile first-dataset
```

Use `default_catalog_name` from the second command as the catalog, with the `default` schema. Don't assume the catalog is named `workspace`.

If the default catalog is `system`, `samples`, or `hive_metastore`, you can't write to it. Ask the user before creating a catalog for them with `CREATE CATALOG IF NOT EXISTS first_dataset`, then use its `default` schema. If they say no, or creating it isn't allowed, ask which catalog to use.

If the workspace has no metastore, stop and tell the user. Unity Catalog has to be assigned to the workspace by an account admin in the account console before any table can be created.

Find the SQL warehouse; trial workspaces have a serverless starter warehouse:

```bash
databricks warehouses list --profile first-dataset --output json
```

## 3. Sign in to the cloud

Follow the reference for the path's cloud. Each one signs in through the browser and checks that the user can read the path.

| Path | Reference |
|---|---|
| `s3://` | the **Amazon S3** section below |
| `abfss://` | the **Azure Data Lake Storage** section below |
| `gs://` | the **Google Cloud Storage** section below |

## 4. Connect the bucket live

For Amazon S3 and Google Cloud Storage, the first table is an external table that reads the bucket directly, so new files show up without reloading. Follow the "Live connection" section for the path's cloud below. The steps are:

- Ask the user first, naming the storage credential, the bucket, and the read-only access you'll grant.
- Create the storage credential, then read the cloud identity Databricks returns for it. Never guess that identity.
- Grant that identity read access on the bucket.
- Check the credential against the path. Cloud permission changes take up to a minute to apply, so retry every 15 seconds for two minutes. Use this check, not a cloud policy simulator, to decide whether access works.
- Create the external location on the bucket, read-only.
- Learn the file's real columns from the bucket, then create the table on the folder and run a real aggregate as the first query. Run each statement through the Statements API (see **Run SQL** below):

  ```sql
  DESCRIBE QUERY SELECT * FROM read_files('<folder-path>/', format => 'csv', header => true, inferSchema => true)
  ```

  ```sql
  CREATE TABLE <catalog>.default.<table> (<columns, in the file's order>)
  USING CSV OPTIONS (header 'true')
  LOCATION '<folder-path>/'
  ```

  For JSON or Parquet, use `USING JSON` or `USING PARQUET` and drop the header option.

If the user says no, the check still fails after two minutes, or the cloud blocks the grant, tell the user why in plain words and use step 5 instead. Say clearly that the table will be a copy that doesn't pick up new files.

For Azure Data Lake Storage, the live connection isn't covered by this skill yet. Use step 5.

## 5. Copy the file into a volume

This path needs no IAM role and no external location, so it works as soon as the user can read the file. The table is a copy and doesn't pick up new files.

1. Copy the file to a local temporary path with the cloud CLI (see the reference).
2. Stage it in a volume:

   ```bash
   databricks volumes create --profile first-dataset --json '{"catalog_name":"<catalog>","schema_name":"default","name":"first_data","volume_type":"MANAGED"}'
   databricks fs cp --profile first-dataset /tmp/<file> "dbfs:/Volumes/<catalog>/default/first_data/<file>"
   ```

3. Preview the file to learn its real columns, then create the table and run a real aggregate as the first query:

   ```sql
   SELECT * FROM read_files('/Volumes/<catalog>/default/first_data/<file>',
                            format => 'csv', header => true, inferSchema => true) LIMIT 5
   ```

   ```sql
   CREATE TABLE <catalog>.default.<table> AS
   SELECT * FROM read_files('/Volumes/<catalog>/default/first_data/<file>',
                            format => 'csv', header => true, inferSchema => true)
   ```

   For JSON or Parquet, set `format` to `json` or `parquet` and drop `header`.

Delta tables (folders with `_delta_log/`) aren't covered by this skill yet.

## A local file or sample data

- **A file on the user's computer.** Skip step 3. Ask for the file's path if the message doesn't have it, create the volume as in step 5, and copy the file straight in:

  ```bash
  databricks fs cp --profile first-dataset <local-file> "dbfs:/Volumes/<catalog>/default/first_data/<file>"
  ```

  Then preview it and create the table as in step 5.

- **Sample data, or no data yet.** Skip steps 3 to 5 and build the table from the samples catalog:

  ```sql
  CREATE TABLE <catalog>.default.<table> AS SELECT * FROM samples.nyctaxi.trips
  ```

  For the first query, use an aggregate such as trips and average fare by pickup ZIP code.

## 6. Report

Show the first query's result as a table, say whether the table is live on the bucket or a copy, and tell the user where it is: **Catalog → `<catalog>` → `default` → `<table>`**. Then offer the follow-up goals from their message.

## Run SQL

Use the Statements API through the CLI:

```bash
databricks api post /api/2.0/sql/statements --profile first-dataset --json \
  '{"warehouse_id":"<id>","statement":"<sql>","wait_timeout":"50s","disposition":"INLINE","format":"JSON_ARRAY"}'
```

- Send one statement per call.
- `wait_timeout` must be `0s` or between `5s` and `50s`. If the state is still `PENDING` or `RUNNING`, poll `databricks api get /api/2.0/sql/statements/<statement_id>` until it ends.
- A stopped warehouse starts on the first statement, which can take a minute.
- To replace a table, drop it first (`DROP TABLE IF EXISTS`). `CREATE OR REPLACE` is not supported for tables backed by CSV files.
- Use `read_files` to read staged files. `CREATE TABLE ... LOCATION '/Volumes/...'` is not supported.

## Cloud: Amazon S3

### Sign in

`aws login` signs in with the AWS console session in the user's browser. It needs AWS CLI 2.32 or later; check with `aws --version` and upgrade if it's older.

```bash
aws login --profile first-dataset --region <bucket-region>
aws sts get-caller-identity --profile first-dataset
```

Run `aws login` in the foreground, with nothing piped after it. It opens the user's browser and waits until they finish, which can take a few minutes, so allow a long timeout. Don't run it in the background or restart it while it's waiting: a restart makes the earlier link stop working. It waits about 10 minutes. If it exits with "The pending authorization ... has expired", run it once more and tell the user to sign in in the new tab, since the old one won't work. If the page shows no account, ask the user to sign in to the AWS console in that browser, then run it again. Use `--remote` only if the user says their browser is on another computer.

If the account signs in through IAM Identity Center, use `aws configure sso --profile first-dataset` instead. Take the start URL and SSO region from the account's AWS access portal; don't guess them.

### Read the data

```bash
aws s3 ls --profile first-dataset s3://<bucket>/<prefix>/
aws s3 cp --profile first-dataset s3://<bucket>/<key> /tmp/<file>
```

### Live connection

Ask first (see Rules), naming the IAM role you'll create, the bucket, and its read-only access. Take `<account>` from `aws sts get-caller-identity --profile first-dataset`, and pick a role name such as `databricks-<bucket>-read`.

1. Create the storage credential. The role doesn't exist yet, so skip validation. Read `external_id` and `unity_catalog_iam_arn` from the response:

   ```bash
   databricks storage-credentials create --profile first-dataset --json \
     '{"name":"<cred>","aws_iam_role":{"role_arn":"arn:aws:iam::<account>:role/<role>"},"read_only":true,"skip_validation":true}'
   ```

2. Create the role. Its trust lets Databricks assume it with that external ID, and lets the role assume itself, which Unity Catalog requires. Its policy reads the bucket:

   ```bash
   aws iam create-role --profile first-dataset --role-name <role> --assume-role-policy-document '{"Version":"2012-10-17","Statement":[
     {"Effect":"Allow","Principal":{"AWS":"<unity_catalog_iam_arn>"},"Action":"sts:AssumeRole","Condition":{"StringEquals":{"sts:ExternalId":"<external_id>"}}},
     {"Effect":"Allow","Principal":{"AWS":"arn:aws:iam::<account>:root"},"Action":"sts:AssumeRole","Condition":{"ArnEquals":{"aws:PrincipalArn":"arn:aws:iam::<account>:role/<role>"}}}]}'
   aws iam put-role-policy --profile first-dataset --role-name <role> --policy-name s3-read --policy-document '{"Version":"2012-10-17","Statement":[
     {"Effect":"Allow","Action":["s3:GetObject","s3:GetObjectVersion","s3:ListBucket","s3:GetBucketLocation"],"Resource":["arn:aws:s3:::<bucket>","arn:aws:s3:::<bucket>/*"]},
     {"Effect":"Allow","Action":"sts:AssumeRole","Resource":"arn:aws:iam::<account>:role/<role>"}]}'
   ```

   If the bucket is encrypted with a KMS key, also allow `kms:Decrypt` on that key.

3. Check the credential, retrying as in step 4:

   ```bash
   databricks storage-credentials validate --profile first-dataset --json \
     '{"storage_credential_name":"<cred>","url":"s3://<bucket>/<prefix>/","read_only":true}'
   ```

   If it still reports that the direct `STS:AssumeRole` check failed, the AWS organization doesn't let outside accounts assume roles in this account. Tell the user their AWS administrator controls that, and use step 5.

4. Create the external location:

   ```bash
   databricks external-locations create --profile first-dataset --json \
     '{"name":"<location>","url":"s3://<bucket>/","credential_name":"<cred>","read_only":true}'
   ```

## Cloud: Azure Data Lake Storage

### Sign in

```bash
az login
az storage account list --query "[].{name:name,group:resourceGroup}" -o table
```

If the user has several subscriptions, select the one that holds the storage account with `az account set --subscription <id>`.

### Read the data

An owner of the storage account can list its containers but can't read files until they hold the **Storage Blob Data Reader** role. Owners don't get it automatically. Check whether the signed-in user has it:

```bash
ME=$(az ad signed-in-user show --query id -o tsv)
SCOPE=$(az storage account show -n <account> -g <group> --query id -o tsv)
az role assignment list --assignee "$ME" --scope "$SCOPE" --include-inherited --query "[].roleDefinitionName" -o tsv
```

If neither Storage Blob Data Reader nor Contributor is listed, ask the user whether to grant Reader to them on that storage account. On a yes:

```bash
az role assignment create --assignee-object-id "$ME" --assignee-principal-type User \
  --role "Storage Blob Data Reader" --scope "$SCOPE"
```

The role usually takes effect within a minute. Then:

```bash
az storage blob list --account-name <account> -c <container> --prefix <prefix>/ --auth-mode login -o table
az storage blob download --account-name <account> -c <container> -n <blob> -f /tmp/<file> --auth-mode login
```

While the role is taking effect, `--auth-mode key` works if the user can list the account's keys. Keep the key in a shell variable and never print it.

### Live connection

Not covered by this skill yet. Use step 5.

## Cloud: Google Cloud Storage

### Sign in

```bash
gcloud auth login
gcloud projects list --format="value(projectId)"
```

Set the project that owns the bucket with `gcloud config set project <project>`.

### Read the data

```bash
gcloud storage ls gs://<bucket>/<prefix>/
gcloud storage cp gs://<bucket>/<object> /tmp/<file>
```

### Live connection

Ask first: name the storage credential and external location you'll create, and the two read-only roles you'll grant on the bucket. Wait for a yes.

1. Create the storage credential. Databricks creates a Google service account for it; read `databricks_gcp_service_account.email` from the response:

   ```bash
   databricks storage-credentials create --profile first-dataset --json \
     '{"name":"<cred>","databricks_gcp_service_account":{}}'
   ```

2. Grant that service account read access on the bucket:

   ```bash
   gcloud storage buckets add-iam-policy-binding gs://<bucket> \
     --member="serviceAccount:<email>" --role=roles/storage.objectViewer
   gcloud storage buckets add-iam-policy-binding gs://<bucket> \
     --member="serviceAccount:<email>" --role=roles/storage.legacyBucketReader
   ```

3. Create the external location. The first attempt right after the grant can fail with an `IOException`; wait 20 to 30 seconds and try again:

   ```bash
   databricks external-locations create --profile first-dataset --json \
     '{"name":"<location>","url":"gs://<bucket>/","credential_name":"<cred>","read_only":true}'
   ```
