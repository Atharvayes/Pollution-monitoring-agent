
import json

from services.groq_client import groq_client

from tools.extraction_tool import extraction_tool
from tools.storage_tool import storage_tool
from tools.query_tool import query_tool
from tools.analytics_tool import analytics_tool


class OrchestratorAgent:

    MAX_TOOL_ITERATIONS = 6

    def __init__(self):

        self.tools = self._define_tools()

        self.system_prompt = """
You are the Orchestrator Agent of an Air Quality Multi-Agent System.

Your responsibility is to understand the user's request and select
the correct tools to fulfill it.

AVAILABLE TOOLS:

1. extract_air_quality_data:
   Retrieves historical and optionally latest air quality data
   from the OpenAQ API. Does not save it to SQLite.

2. store_air_quality_data:
   Extracts air quality data from OpenAQ and saves it to SQLite.

3. get_average_pollutant:
   Retrieves average, minimum, maximum and count for one pollutant.

4. get_daily_pollutant_trend:
   Retrieves daily average pollutant readings from SQLite.

5. get_pollutant_summary:
   Retrieves summary statistics for all available pollutants.

6. generate_air_quality_dashboard:
   Generates Plotly charts and a combined dashboard.

RULES:

- Use tools whenever the user asks for actual air-quality data,
  calculations, or charts.
- Never invent air-quality readings or statistics.
- Do not claim that data was stored unless the storage tool succeeds.
- Do not claim that a dashboard was generated unless the analytics
  tool succeeds.
- If the user asks to fetch and store data, use the storage tool.
- If the user asks only to retrieve existing data, use query tools.
- If the user asks for a chart or dashboard, use the analytics tool.
- Use the exact city, pollutant and date range provided by the user.
- Never invent missing dates or city names.
- If required information is missing, ask the user for clarification.
- Dates must use YYYY-MM-DD format.
- Explain tool results clearly and concisely.
- If a tool fails, explain the failure rather than inventing success.
- You may call multiple tools when a task requires multiple steps.
"""

    # --------------------------------------------------
    # DEFINE TOOLS AVAILABLE TO GROQ
    # --------------------------------------------------

    def _define_tools(self):

        return [

            {
                "type": "function",
                "function": {
                    "name": "extract_air_quality_data",
                    "description": (
                        "Fetch historical and latest air quality data "
                        "from OpenAQ without storing it in SQLite."
                    ),
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "city": {"type": "string"},
                            "country": {"type": "string"},
                            "start_date": {
                                "type": "string",
                                "description": "YYYY-MM-DD"
                            },
                            "end_date": {
                                "type": "string",
                                "description": "YYYY-MM-DD"
                            },
                            "pollutants": {
                                "type": "array",
                                "items": {"type": "string"}
                            },
                            "include_latest": {"type": "boolean"}
                        },
                        "required": [
                            "city",
                            "start_date",
                            "end_date"
                        ]
                    }
                }
            },

            {
                "type": "function",
                "function": {
                    "name": "store_air_quality_data",
                    "description": (
                        "Fetch air quality data from OpenAQ and persist "
                        "it in the SQLite database."
                    ),
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "city": {"type": "string"},
                            "country": {"type": "string"},
                            "start_date": {
                                "type": "string",
                                "description": "YYYY-MM-DD"
                            },
                            "end_date": {
                                "type": "string",
                                "description": "YYYY-MM-DD"
                            },
                            "pollutants": {
                                "type": "array",
                                "items": {"type": "string"}
                            },
                            "include_latest": {"type": "boolean"}
                        },
                        "required": [
                            "city",
                            "start_date",
                            "end_date"
                        ]
                    }
                }
            },

            {
                "type": "function",
                "function": {
                    "name": "get_average_pollutant",
                    "description": (
                        "Get average, minimum, maximum and count "
                        "for one pollutant from stored data."
                    ),
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "city": {"type": "string"},
                            "pollutant": {"type": "string"},
                            "start_date": {"type": "string"},
                            "end_date": {"type": "string"}
                        },
                        "required": [
                            "city",
                            "pollutant",
                            "start_date",
                            "end_date"
                        ]
                    }
                }
            },

            {
                "type": "function",
                "function": {
                    "name": "get_daily_pollutant_trend",
                    "description": (
                        "Get daily average, minimum and maximum "
                        "readings for a pollutant."
                    ),
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "city": {"type": "string"},
                            "pollutant": {"type": "string"},
                            "start_date": {"type": "string"},
                            "end_date": {"type": "string"}
                        },
                        "required": [
                            "city",
                            "pollutant",
                            "start_date",
                            "end_date"
                        ]
                    }
                }
            },

            {
                "type": "function",
                "function": {
                    "name": "get_pollutant_summary",
                    "description": (
                        "Get average, minimum, maximum and count "
                        "for all stored pollutants."
                    ),
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "city": {"type": "string"},
                            "start_date": {"type": "string"},
                            "end_date": {"type": "string"}
                        },
                        "required": [
                            "city",
                            "start_date",
                            "end_date"
                        ]
                    }
                }
            },

            {
                "type": "function",
                "function": {
                    "name": "generate_air_quality_dashboard",
                    "description": (
                        "Generate a Plotly dashboard with pollutant "
                        "trends, pollutant overview and station comparison."
                    ),
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "city": {"type": "string"},
                            "start_date": {"type": "string"},
                            "end_date": {"type": "string"},
                            "pollutant": {"type": "string"}
                        },
                        "required": [
                            "city",
                            "start_date",
                            "end_date"
                        ]
                    }
                }
            }
        ]

    # --------------------------------------------------
    # EXECUTE THE SELECTED TOOL
    # --------------------------------------------------

    def execute_tool(self, tool_name, arguments):

        print(f"\n[ORCHESTRATOR] Executing: {tool_name}")
        print("[ORCHESTRATOR] Arguments:", arguments)

        if tool_name == "extract_air_quality_data":

            result = extraction_tool.extract(
                city=arguments["city"],
                country=arguments.get("country", "India"),
                start_date=arguments["start_date"],
                end_date=arguments["end_date"],
                pollutants=arguments.get(
                    "pollutants",
                    ["pm25", "pm10", "no2"]
                ),
                include_latest=arguments.get(
                    "include_latest", True
                )
            )

            # Return only a concise summary to the LLM.
            return {
                "status": "success",
                "city": result["city"],
                "summary": result["summary"]
            }

        elif tool_name == "store_air_quality_data":

            return storage_tool.store(
                city=arguments["city"],
                country=arguments.get("country", "India"),
                start_date=arguments["start_date"],
                end_date=arguments["end_date"],
                pollutants=arguments.get(
                    "pollutants",
                    ["pm25", "pm10", "no2"]
                ),
                include_latest=arguments.get(
                    "include_latest", True
                )
            )

        elif tool_name == "get_average_pollutant":

            return query_tool.get_average_pollutant(
                city=arguments["city"],
                pollutant=arguments["pollutant"],
                start_date=arguments["start_date"],
                end_date=arguments["end_date"]
            )

        elif tool_name == "get_daily_pollutant_trend":

            return query_tool.get_daily_averages(
                city=arguments["city"],
                pollutant=arguments["pollutant"],
                start_date=arguments["start_date"],
                end_date=arguments["end_date"]
            )

        elif tool_name == "get_pollutant_summary":

            return query_tool.get_pollutant_summary(
                city=arguments["city"],
                start_date=arguments["start_date"],
                end_date=arguments["end_date"]
            )

        elif tool_name == "generate_air_quality_dashboard":

            return analytics_tool.generate_dashboard(
                city=arguments["city"],
                start_date=arguments["start_date"],
                end_date=arguments["end_date"],
                pollutant=arguments.get("pollutant", "pm25")
            )

        else:
            raise ValueError(f"Unknown tool: {tool_name}")

    # --------------------------------------------------
    # MAIN AGENT LOOP
    # --------------------------------------------------

    def run(self, user_message):

        print("\n========================================")
        print("       ORCHESTRATOR AGENT STARTED")
        print("========================================")

        messages = [
            {
                "role": "system",
                "content": self.system_prompt
            },
            {
                "role": "user",
                "content": user_message
            }
        ]

        for iteration in range(self.MAX_TOOL_ITERATIONS):

            print(
                f"\n[ORCHESTRATOR] Reasoning iteration "
                f"{iteration + 1}"
            )

            response = groq_client.chat_with_tools(
                messages=messages,
                tools=self.tools,
                tool_choice="auto"
            )

            # Add the assistant response to conversation history.
            messages.append(
                response.model_dump(exclude_none=True)
            )

            # If there are no tool calls, the agent has
            # finished producing its response.
            if not response.tool_calls:

                final_response = response.content or (
                    "I could not generate a response."
                )

                print("\n[ORCHESTRATOR] Task completed.")

                return {
                    "status": "success",
                    "response": final_response,
                    "iterations": iteration + 1
                }

            # Execute every requested tool call.
            for tool_call in response.tool_calls:

                tool_name = tool_call.function.name

                try:
                    arguments = json.loads(
                        tool_call.function.arguments
                    )

                    result = self.execute_tool(
                        tool_name,
                        arguments
                    )

                    tool_result = {
                        "status": "success",
                        "result": result
                    }

                except Exception as error:

                    print(
                        f"[ORCHESTRATOR] Tool failed: {error}"
                    )

                    tool_result = {
                        "status": "error",
                        "error": str(error)
                    }

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(
                        tool_result,
                        default=str
                    )
                })

        return {
            "status": "iteration_limit",
            "response": (
                "The request could not be completed within "
                "the maximum tool execution iterations."
            ),
            "iterations": self.MAX_TOOL_ITERATIONS
        }


orchestrator_agent = OrchestratorAgent()
