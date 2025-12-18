from mcp import stdio_client, StdioServerParameters
from strands import Agent
from strands.tools.mcp import MCPClient
import os

class DynatraceAgent:
    def __init__(self):
        # The agent relies on environment variables for Dynatrace credentials
        # DYNATRACE_ENV_URL and DYNATRACE_API_TOKEN (or Client ID/Secret depending on the MCP server impl)
        # We assume the user has set these up.

        # Initialize the MCP client for Dynatrace
        self.mcp_client = MCPClient(lambda: stdio_client(
            StdioServerParameters(
                command="npx",
                args=["-y", "@dynatrace-oss/dynatrace-mcp-server"]
            )
        ))

    def analyze_performance_test(self, test_details: str):
        """
        Analyzes the performance test results based on the provided details.

        Args:
            test_details (str): Description of the test timeframe, service names, or specific IDs to investigate.
        """
        # Proper lifecycle management using context manager
        try:
            with self.mcp_client:
                # Fetch tools while connected
                tools = self.mcp_client.list_tools_sync()

                agent = Agent(
                    tools=tools,
                    system_prompt="""You are a Dynatrace Analysis Agent.
Your goal is to review key parameters for performance test results and provide root causes.
Use the available Dynatrace tools to fetch metrics, problems, and logs.
Analyze the data to identify performance bottlenecks or errors."""
                )

                prompt = f"""
                Please review the key parameters for the performance test results.
                Context: {test_details}

                Tasks:
                1. Identify any performance degradation or failures.
                2. Investigate the root cause using Dynatrace data (metrics, logs, problems).
                3. Provide a summary of findings and the root cause.
                """

                response = agent.invoke(prompt)
                return response
        except Exception as e:
            print(f"Error during Dynatrace analysis: {e}")
            raise
