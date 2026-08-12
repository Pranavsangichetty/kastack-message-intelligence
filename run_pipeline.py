from src.pipeline import run_pipeline

if __name__ == "__main__":
    _, _, _, summary = run_pipeline(
        "messages.csv",
        "mandatory_demo_ids.csv",
        "outputs",
    )
    print(summary)
