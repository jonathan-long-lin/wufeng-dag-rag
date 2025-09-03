from dagster import ScheduleDefinition, daily_schedule
from dagster_project.jobs.etl_job import run_etl_job

@daily_schedule(
    job=run_etl_job,
    start_date="2023-10-01",
    execution_time="00:00",  # UTC time for daily execution
    name="daily_etl_schedule",
)
def create_daily_schedule(context):
    context.log.info("Running daily ETL job.")
    return {}  # Return any necessary schedule context if needed