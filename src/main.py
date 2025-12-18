import os
import sys

# Ensure we can import from src
sys.path.append(os.path.join(os.getcwd(), "src"))

from dynatrace_agent import DynatraceAgent
from mongo_agent import MongoAgent

def main():
    print("Initializing agents...")

    # Example usage (commented out because it requires real connections/credentials)

    # 1. Dynatrace Agent
    # dt_agent = DynatraceAgent()
    # print("Analyzing Dynatrace Performance Test...")
    # response = dt_agent.analyze_performance_test("Test run ID: 12345, Timeframe: last 1 hour")
    # print(response)

    # 2. Mongo Agent
    # mongo_agent = MongoAgent(connection_string="mongodb://user:pass@host:27017")
    # print("Analyzing Mongo Performance...")
    # response = mongo_agent.analyze_pt_performance(db_name="my_database")
    # print(response)

    print("Agents implemented successfully. Refer to src/test_agents.py for mocked execution.")

if __name__ == "__main__":
    main()
