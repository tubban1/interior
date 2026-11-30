# Interior OpenAI plugin package — unified candidate 0.2.0

This unsubmitted portable package declares one remote MCP, mixed public planning and OAuth-protected private project operations, and a CIMD-preferred OAuth client. It must not be used to represent the current production deployment until the unified candidate is independently accepted and cut over.

- plugin.json: listing, existing icons, five positive and three negative review cases
- mcp.json: HTTPS Streamable HTTP endpoint and mixed OAuth declaration
- review_test_cases.json: exact case mirror

Run `python tools/review/check_tool_contract.py` and `python tools/review/check_submission_package.py` from the repository root. These verify the unified candidate, not production. Use `--submission-gate` for the explicit live evidence blocker.

Live ChatGPT OAuth/PKCE, independent Claude review, final production scan, domain challenge, demo recording and publisher approval are not established by these checks. No secrets or invented proof are included. Do not upload before those gates and the actual deployment binding are verified.

References: https://developers.openai.com/plugins/build/plugins and https://developers.openai.com/plugins/build/auth .
