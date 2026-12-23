import mlflow
mlflow.set_tracking_uri("sqlite:///mlruns.db")
mlflow.set_experiment("Telco_Churn_Prediction")

client = mlflow.tracking.MlflowClient()
experiment = client.get_experiment_by_name("Telco_Churn_Prediction")
print(f"Experiment ID: {experiment.experiment_id}")

runs = client.search_runs(experiment_ids=[experiment.experiment_id])
print(f"Found {len(runs)} runs.")

if len(runs) > 0:
    for run in runs:
        print(f"Run ID: {run.info.run_id} | Name: {run.info.run_name}")
        print("Metrics logged:")
        for k, v in run.data.metrics.items():
            print(f"  {k}: {v}")

        print("Artifacts:")
        try:
            artifacts = client.list_artifacts(run.info.run_id)
            for a in artifacts:
                print(f"  {a.path}")
                if a.is_dir:
                    sub = client.list_artifacts(run.info.run_id, a.path)
                    for sa in sub:
                        print(f"    {sa.path}")
        except Exception as e:
            print(f"  Error loading artifacts: {e}")
        print("-" * 40)

models = client.search_registered_models()
for m in models:
    print(f"Registered Model: {m.name}")
