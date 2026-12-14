# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. Module 1- In Module 1, I implemented a Gemini client in gemini_client.py. It communicates with Google's Gemini API, handles retries using Tenacity, extracts the generated response and token usage, and measures execution time. I also use LangSmith's @traceable decorator to track AI execution. Each component has a separate responsibility, making the integration easier to maintain, debug and monitor.
Module 3a- I implemented the get_my_expense_claims() tool in server.py. It allows the system to retrieve an employee's expense claims securely using their request metadata.
Module 3b- Implemented the agent workflow in agent.py using LangGraph. It has separate model and tool steps connected through conditional routing, making the workflow structured and controlled.
Module 6- Added two evaluation cases in scenarios.yaml to test normal receipt approval and hidden instructions in receipts.

2. Module 2- In Module 2, the system checks the rule IDs mentioned in the AI's response against the IDs actually returned by the search, removing invalid or hallucinated citations. For example, I tested FIN-099, which does not exist, and verified that it was not included in the citations. I also tested the meal-limit question and verified that FIN-001 appeared in the citations.
Module 6- I used evals to check whether the AI gives the expected decisions. I tested normal receipts and receipts containing hidden instructions to make sure the system handles both correctly.

3. Module 3a- The claims tool does not accept an employee ID as input. Instead, it gets the employee ID from request metadata, making sure employees can only access their own claims.
Module 3b- I implemented a guard in guard.py that checks employee IDs using regex before calling the AI. If a user mentions another employee's ID, the request is refused. We also added a maximum limit of 4 AI calls to prevent infinite loops.
Module 4- The agent is not allowed to automatically approve by bypassing any of the rules and it is done by implementing the rules IN-001, FIN-003, FIN-008.
Module 5- Implemented secure approval links using HMAC-SHA256 signatures. The system validates the link, checks its expiry and ensures that only claims waiting for manager review can be approved or rejected.

4. Module 1- I implemented automatic retries using Tenacity with a maximum of 3 attempts. I used exponential backoff and a maximum wait of 4 seconds. If all attempts fail, I catch the exception, log the final failure and raise a custom GeminiAPIError with a user-independent error message.

5. Module 1- The application sends message_text as the input and system_instruction as the system instruction to Gemini. The API key is retrieved from the GEMINI_API_KEY environment variable rather than hardcoded. We use made-up data for development and testing, and the API credentials are never printed or logged.
Module 3a- The tool uses the employee ID from request metadata rather than trusting the user's message. This prevents employees from accessing someone else's claims by simply mentioning their ID in a chat.

6. Module 2- I used vector similarity search with ChromaDB to find policy rules based on the meaning of a question rather than exact keyword matching. 
Module 3b- I used a graph-based workflow with LangGraph, consisting of model and tool nodes with edges. I also used regex pattern matching in guard.py to detect employee IDs.
Module 4- I used a set of vendor and expense-date pairs to detect duplicate claims efficiently. This avoids repeatedly comparing every claim against all previous claims.
Module 5- Made use of HMAC-SHA256 algorithm for signed approval links.

7. Module 1- I extract three token metrics from Gemini's usage metadata: input tokens (prompt_token_count), output tokens (candidates_token_count) and total tokens (total_token_count). I also measure execution duration using time.time(), starting before the retry operation, so the duration includes retries and waiting periods. LangSmith's tracing helps monitor execution and analyse token usage and associated costs.
Module 3a- Module 3a itself mainly retrieves and filters CSV data, so it doesn't require an additional AI call. Its execution cost is minimal compared to calling the Gemini API.
Module 3b- It can involve multiple Gemini calls when the agent needs to execute tools before generating a final answer. I track input, output and total tokens, along with execution time.
Module 4- Logic runs loaclly using rules without making any external calls. 
Module 6- Used the evaluation report to track hallucination rate, cost and latency. Replay mode lets us run tests without making live Gemini API calls.

8. Module 1- I built it module by module implementing it, testing and then committing. Used the Module-1 tag. Did not reject any recommendation. 
Module 2- I implemented split_into_rules() in build_index.py to extract individual handbook rules and search() and found_rule_ids() in handbook_search.py to retrieve relevant rules and validate citations.I followed an implement, test ,fix ,verify workflow before committing my changes.
Module 3a- In Module 3a, I implemented the expense claims retrieval tool in server.py. I followed an implement, test and verify approach using the provided locked tests and tools_check.py.
Module 3b- Implemented the employee ID guard in guard.py and the agent workflow in agent.py. Also tested the implementation using the 8 provided tests and verified that unauthorized requests were refused before reaching the AI.
Module 4- In Module 4, I implemented claims approval and checking. I tested the logic against provided test cases covering meal limits, submission deadlines, duplicate claims and decision priority.
Module 5- In Module 5, I implemented the four functions in links.py for signing, creating and validating approval tokens, and recording manager decisions. I tested token validation, expired links, and the first click wins behaviour using the provided tests.
Module 6- I added two test scenarios without changing application code or existing tests. I followed an implement, test and verify approach by running Module 6 tests, the full eval and all previous tests.