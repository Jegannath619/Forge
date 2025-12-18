from strands import Agent, tool
import pymongo
import os
from typing import Dict, Any, List

class MongoStatsTool:
    def __init__(self, connection_string: str = "mongodb://localhost:27017/"):
        self.connection_string = connection_string
        self.client = None

    def _get_client(self):
        if not self.client:
            self.client = pymongo.MongoClient(self.connection_string)
        return self.client

    @tool(description="Get server status and statistics from MongoDB")
    def get_server_status(self) -> Dict[str, Any]:
        """
        Retrieves the server status which provides an overview of the database state,
        including connections, memory usage, and operation counters.
        """
        client = self._get_client()
        db = client.admin
        return db.command("serverStatus")

    @tool(description="Get statistics for a specific database")
    def get_db_stats(self, db_name: str) -> Dict[str, Any]:
        """
        Retrieves statistics for the specified database, including storage size,
        collection count, and index size.
        """
        client = self._get_client()
        db = client[db_name]
        return db.command("dbStats")

    @tool(description="Get currently running operations")
    def get_current_ops(self) -> List[Dict[str, Any]]:
        """
        Retrieves a list of currently running operations, useful for identifying slow queries.
        """
        client = self._get_client()
        db = client.admin
        return db.command("currentOp", {"allUsers": True}).get("inprog", [])

class MongoAgent:
    def __init__(self, connection_string: str = "mongodb://localhost:27017/"):
        self.mongo_tools = MongoStatsTool(connection_string)

        self.agent = Agent(
            tools=[
                self.mongo_tools.get_server_status,
                self.mongo_tools.get_db_stats,
                self.mongo_tools.get_current_ops
            ],
            system_prompt="""You are a Mongo Analysis Assistant.
Your goal is to analyze database performance during performance tests (PT).
Use the provided tools to check server status, database statistics, and current operations.
Look for high memory usage, high connection counts, slow operations, or lock contention."""
        )

    def analyze_pt_performance(self, db_name: str = "test"):
        """
        Analyzes the database performance.
        """
        prompt = f"""
        Analyze the MongoDB performance for database '{db_name}'.
        1. Check the server status for overall health (connections, memory).
        2. Check the database statistics for '{db_name}'.
        3. Check for any long-running or blocking operations.
        4. Provide a report on the database health and any potential bottlenecks found during the PT.
        """

        return self.agent.invoke(prompt)
