# Deploying MCP Servers

> [!NOTE]
> Configuration examples that use a `/sse` endpoint target the legacy HTTP+SSE
> transport. MCP `2026-07-28` remote servers use Streamable HTTP, normally at a
> server-defined endpoint such as `/mcp`.

Deploying your MCP server allows others to access its tools and resources beyond your local environment. There are several deployment strategies to consider, depending on your requirements for scalability, reliability, and ease of management. Below you'll find guidance for deploying MCP servers locally, in containers, and to the cloud.

## Overview

This lesson covers how to deploy your MCP Server app.

## Learning Objectives

By the end of this lesson, you will be able to:

- Evaluate different deployment approaches.
- Deploy your app.

## Local development and deployment

If your server is meant to be consumed by running on users machine, you can follow the following steps:

1. **Download the server**. If you didn't write the server, then download it first to your machine. 
1. **Start the server process**: Run your MCP server application 

For HTTP-based servers, using Streamable HTTP or the legacy SSE transport (not needed for a stdio server, which the client starts itself):

1. **Configure networking**: Ensure the server is accessible on the expected port
1. **Connect clients**: Use local connection URLs including the MCP endpoint, like `http://localhost:3000/mcp` for Streamable HTTP or `http://localhost:8000/sse` for SSE

## Cloud Deployment

MCP servers can be deployed to various cloud platforms:

- **Serverless Functions**: Deploy lightweight MCP servers as serverless functions
- **Container Services**: Use services like Azure Container Apps, AWS ECS, or Google Cloud Run
- **Kubernetes**: Deploy and manage MCP servers in Kubernetes clusters for high availability

### Example: Azure Container Apps

Azure Container Apps can host remote MCP servers. The sample used below is a weather server that uses the legacy HTTP+SSE transport with MCP Python SDK 1.x; the same deployment steps apply to a Streamable HTTP server.

You need Python 3.13 or later, [uv](https://docs.astral.sh/uv/), and the [Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli) for the deployment step.

Here's how you can go about it:

1. Clone a repo:

  ```sh
  git clone https://github.com/anthonychu/azure-container-apps-mcp-sample.git
  ```

1. Run it locally to test things out (from the cloned `azure-container-apps-mcp-sample` folder). `API_KEYS` is a comma-separated list of the keys the server accepts in the `x-api-key` header:

  ```sh
  cd azure-container-apps-mcp-sample
  uv venv
  uv sync

  # linux/macOS
  export API_KEYS=<AN_API_KEY>
  # windows
  set API_KEYS=<AN_API_KEY>

  uv run fastapi dev main.py
  ```

1. To try it locally, create an *mcp.json* file in a *.vscode* directory and add the following content:

  ```json
  {
      "inputs": [
          {
              "type": "promptString",
              "id": "weather-api-key",
              "description": "Weather API Key",
              "password": true
          }
      ],
      "servers": {
          "weather-sse": {
              "type": "sse",
              "url": "http://localhost:8000/sse",
              "headers": {
                  "x-api-key": "${input:weather-api-key}"
              }
          }
      }
  }
  ```

  Once the SSE server is started, you can click the play icon in the JSON file and enter one of your `API_KEYS` values when prompted. You should now see tools on the server being picked up by GitHub Copilot, see the Tool icon.

1. To deploy, run the following command:

  ```sh
  az containerapp up -g <RESOURCE_GROUP_NAME> -n weather-mcp --environment mcp -l westus --env-vars API_KEYS=<AN_API_KEY> --source .
  ```

There you have it, deploy it locally, deploy it to Azure through these steps.

## Applied Lab — Typed Tool Dispatch (Evaluation Experiment)

This local contract fixture illustrates how a deployed MCP endpoint enforces **tool name** allowlisting, **argument schema** validation, **dispatch**, and **structured error envelopes**, and compares three controlled configurations on a deterministic 6-call batch.

- **Simulation & scope label:** Local Python 3 standard-library fixture (`CORE_FIXTURE_CALLS` and `EXPERIMENT_CASES`) only — no MCP `stdio`/HTTP transport, no Docker, no `uv`/FastAPI server, no Azure deployment, and no claims about real-world model accuracy.
- **Controlled comparison:** Compares `strict_allowlist_and_schema` (`1.0` contract pass rate, `0` unwanted executions), `permissive_coercion_with_allowlist` (`0.5` pass rate, `3` unwanted executions), and `add_only_minimal_allowlist` (`0.8333` pass rate, `1` false rejection of `multiply`).
- **Lab guide & checks:** See [Applied Lab R49-T029](./applied-labs/r49-t029/README.md) (`03-GettingStarted/09-deployment/applied-labs/r49-t029/example.py` and `test_example.py`).

Run from the repository root with Python 3 (standard library only):

```bash
python3 03-GettingStarted/09-deployment/applied-labs/r49-t029/example.py
```

Expected output:

```json
{
  "mode": "local_contract_fixture",
  "contract_executed_tools": [
    "add",
    "multiply"
  ],
  "contract_results": [
    {
      "ok": true,
      "tool": "add",
      "result": 5
    },
    {
      "ok": true,
      "tool": "multiply",
      "result": 6
    },
    {
      "ok": false,
      "tool": "delete_table",
      "error": {
        "code": "unknown_tool",
        "message": "Tool 'delete_table' is not in the allowlist."
      }
    },
    {
      "ok": false,
      "tool": "add",
      "error": {
        "code": "invalid_arguments",
        "message": "Argument 'a' must be a finite number (int or float, not bool or str)."
      }
    }
  ],
  "experiment": [
    {
      "config": "strict_allowlist_and_schema",
      "total_calls": 6,
      "correct_decisions": 6,
      "contract_pass_rate": 1.0,
      "executed_count": 2,
      "rejected_count": 4,
      "unwanted_executions": 0,
      "false_rejections": 0,
      "trade_off": "Meets every allowlist and numeric-schema requirement with zero unwanted executions."
    },
    {
      "config": "permissive_coercion_with_allowlist",
      "total_calls": 6,
      "correct_decisions": 3,
      "contract_pass_rate": 0.5,
      "executed_count": 5,
      "rejected_count": 1,
      "unwanted_executions": 3,
      "false_rejections": 0,
      "trade_off": "Accepts string/bool inputs and extra keys, causing 3 unwanted executions on invalid schemas."
    },
    {
      "config": "add_only_minimal_allowlist",
      "total_calls": 6,
      "correct_decisions": 5,
      "contract_pass_rate": 0.8333,
      "executed_count": 1,
      "rejected_count": 5,
      "unwanted_executions": 0,
      "false_rejections": 1,
      "trade_off": "Reduces exposed tools to 1, preventing unwanted executions at the cost of rejecting valid multiply calls."
    }
  ]
}
```

Run the automated checks:

```bash
python3 -m unittest discover -s 03-GettingStarted/09-deployment/applied-labs/r49-t029 -p "test_*.py"
```

## Additional Resources

- [Azure Functions + MCP](https://learn.microsoft.com/en-us/samples/azure-samples/remote-mcp-functions-dotnet/remote-mcp-functions-dotnet/)
- [Azure Container Apps article](https://techcommunity.microsoft.com/blog/appsonazureblog/host-remote-mcp-servers-in-azure-container-apps/4403550)
- [Azure Container Apps MCP repo](https://github.com/anthonychu/azure-container-apps-mcp-sample)


## What's Next

- Next: [Advanced Server Topics](../10-advanced/README.md)