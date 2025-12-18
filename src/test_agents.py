import unittest
from unittest.mock import MagicMock, patch
import sys
import os

# Add src to path
sys.path.append(os.path.join(os.getcwd(), "src"))

from dynatrace_agent import DynatraceAgent
from mongo_agent import MongoAgent, MongoStatsTool

class TestAgents(unittest.TestCase):

    @patch("dynatrace_agent.MCPClient")
    @patch("dynatrace_agent.Agent")
    def test_dynatrace_agent(self, mock_agent_cls, mock_mcp_client_cls):
        # Mocking the MCP Client instance and context manager
        mock_client_instance = MagicMock()
        mock_mcp_client_cls.return_value = mock_client_instance

        # Mock __enter__ and __exit__ for the context manager
        mock_client_instance.__enter__.return_value = mock_client_instance
        mock_client_instance.__exit__.return_value = None

        # Mock list_tools_sync
        mock_client_instance.list_tools_sync.return_value = ["mock_tool_1", "mock_tool_2"]

        # Mocking the Agent class and instance
        mock_agent_instance = MagicMock()
        mock_agent_cls.return_value = mock_agent_instance
        mock_agent_instance.invoke.return_value = "Root cause found: High CPU usage in service X."

        dt_agent = DynatraceAgent()

        result = dt_agent.analyze_performance_test("Test ID 123")

        print(f"\nDynatrace Agent Result: {result}")

        self.assertEqual(result, "Root cause found: High CPU usage in service X.")

        # Verify interactions
        mock_client_instance.__enter__.assert_called_once()
        mock_client_instance.list_tools_sync.assert_called_once()
        mock_agent_cls.assert_called_once_with(
            tools=["mock_tool_1", "mock_tool_2"],
            system_prompt=unittest.mock.ANY
        )
        mock_agent_instance.invoke.assert_called_once()
        mock_client_instance.__exit__.assert_called_once()

    @patch("pymongo.MongoClient")
    @patch("mongo_agent.Agent")
    def test_mongo_agent(self, mock_agent_cls, mock_mongo_client_cls):
        # Mocking MongoDB client
        mock_client = MagicMock()
        mock_mongo_client_cls.return_value = mock_client
        mock_db = MagicMock()
        mock_client.__getitem__.return_value = mock_db
        mock_client.admin.command.return_value = {"ok": 1} # Mock serverStatus/currentOp
        mock_db.command.return_value = {"ok": 1} # Mock dbStats

        # Mocking the Agent
        mock_agent_instance = MagicMock()
        mock_agent_cls.return_value = mock_agent_instance
        mock_agent_instance.invoke.return_value = "Database health is good. No slow queries."

        mongo_agent = MongoAgent()

        result = mongo_agent.analyze_pt_performance("test_db")

        print(f"\nMongo Agent Result: {result}")

        self.assertEqual(result, "Database health is good. No slow queries.")
        mock_agent_cls.assert_called_once()
        mock_agent_instance.invoke.assert_called_once()

    def test_mongo_tools(self):
        # Test the tools directly with mocked pymongo
        with patch("pymongo.MongoClient") as mock_mongo:
            mock_client = MagicMock()
            mock_mongo.return_value = mock_client

            # Mock responses
            mock_client.admin.command.side_effect = [
                {"connections": {"current": 10}}, # serverStatus
                {"inprog": []} # currentOp
            ]
            mock_client["test_db"].command.return_value = {"storageSize": 1024}

            tool = MongoStatsTool()

            # Test get_server_status
            status = tool.get_server_status()
            self.assertEqual(status["connections"]["current"], 10)

            # Test get_db_stats
            stats = tool.get_db_stats("test_db")
            self.assertEqual(stats["storageSize"], 1024)

            # Test get_current_ops
            ops = tool.get_current_ops()
            self.assertEqual(ops, [])

if __name__ == "__main__":
    unittest.main()
