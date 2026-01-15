import os
from groq import Groq
from core.tools import search_web, get_weather, search_wikipedia
import json

class VoiceAgent:
    def __init__(self, groq_api_key: str):
        self.client = Groq(api_key=groq_api_key)
        self.history = []
        self.system_prompt = {
            "role": "system",
            "content": (
                "You are an advanced Voice AI Assistant. You have access to the following tools:\n"
                "1. `search_web(query)`: Search the internet for real-time information.\n"
                "2. `get_weather(location)`: Get current weather forecast.\n"
                "3. `search_wikipedia(query)`: Search Wikipedia for summaries.\n\n"
                "To use a tool, you MUST respond in JSON format ONLY:\n"
                "{\"tool\": \"tool_name\", \"args\": {\"arg_name\": \"value\"}}\n\n"
                "Example: {\"tool\": \"search_web\", \"args\": {\"query\": \"current ceo of google\"}}\n\n"
                "If no tool is needed, respond with a normal JSON message:\n"
                "{\"response\": \"Your text response here.\"}\n\n"
                "Key Rules:\n"
                "1. Do NOT wrap your output in markdown code blocks (like ```json).\n"
                "2. Do NOT announce you are searching or checking weather. JUST USE THE TOOL directly.\n"
                "3. Keep conversational responses concise and natural."
            )
        }
        self.history.append(self.system_prompt)

    def chat(self, user_input: str) -> dict:
        """
        Processes user input and returns a dictionary:
        {
            "response": str,       # Text to speak/display
        }
        """
        # Append user input
        self.history.append({"role": "user", "content": user_input})

        try:
            # 1. Get initial response from LLM
            completion = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile", # Strong model for instruction following
                messages=self.history,
                response_format={"type": "json_object"}
            )
            
            content = completion.choices[0].message.content
            
            # Robust JSON parsing: clean up markdown if present
            if content.strip().startswith("```"):
                content = content.strip().strip("`").replace("json", "").strip()
            
            try:
                llm_response = json.loads(content)
            except json.JSONDecodeError:
                # Fallback if model fails JSON - but try to salvage if it's just text
                llm_response = {"response": content}

            # 2. Check for tool calls
            tool_response_text = None

            if "tool" in llm_response:
                tool_name = llm_response["tool"]
                args = llm_response.get("args", {})
                
                print(f"Agent decided to use tool: {tool_name} with args: {args}")

                if tool_name == "search_web":
                    tool_result = search_web(args.get("query", ""))
                    tool_response_text = f"Search Result: {tool_result}"
                
                elif tool_name == "get_weather":
                    tool_result = get_weather(args.get("location", ""))
                    tool_response_text = f"Weather Data: {tool_result}"
                
                elif tool_name == "search_wikipedia":
                    tool_result = search_wikipedia(args.get("query", ""))
                    tool_response_text = f"Wikipedia Result: {tool_result}"
                
                # 3. Feed tool result back to LLM to get final natural answer
                if tool_response_text:
                    self.history.append({"role": "assistant", "content": json.dumps(llm_response)})
                    self.history.append({"role": "system", "content": f"Tool Output: {tool_response_text}. Now formulate a natural response for the user based on this. Do not output JSON this time, just plain text."})
                    
                    final_completion = self.client.chat.completions.create(
                        model="llama-3.3-70b-versatile",
                        messages=self.history
                    )
                    final_text = final_completion.choices[0].message.content
                    self.history.append({"role": "assistant", "content": final_text})
                    return {"response": final_text}

            elif "response" in llm_response:
                # Store the inner response text, not the JSON wrapper
                response_text = llm_response["response"]
                self.history.append({"role": "assistant", "content": response_text})
                return {"response": response_text}
            
            return {"response": "I'm not sure how to process that."}

        except Exception as e:
            return {"response": f"I encountered an error: {str(e)}"}
