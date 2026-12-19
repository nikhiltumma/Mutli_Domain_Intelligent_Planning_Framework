# Requirements Traceability Matrix

## Purpose

Track the relationship between requirements,
implementation components and verification evidence.

## Requirement Mapping

| ID    | Implementation                                                          | Verification Status              |
| ----- | ----------------------------------------------------------------------- | -------------------------------- |
| FR-01 | main.py: create_goal, list_goals, get_goal                              | Tests pending                    |
| FR-02 | main.py: create_journal, list_journals, get_journal                     | Tests pending                    |
| FR-03 | extraction.py: extract_journal; main.py: extract_journal_entry          | Tests pending                    |
| FR-04 | main.py: upload_goal_document, list_goal_documents; document_storage.py | Tests pending                    |
| FR-05 | planning.py: generate_plan; main.py: create_ai_plan, list_goal_plans    | Manual execution passed          |
| FR-06 | main.py: create_task, list_tasks, complete_task                         | Tests pending                    |
| FR-07 | progress.py: calculate_goal_progress; main.py: create_progress_snapshot | Tests pending                    |
| FR-08 | Future domain classifier                                                | Not implemented                  |
| FR-09 | Future dependency graph                                                 | Not implemented                  |
| FR-10 | Future cycle detection algorithm                                        | Not implemented                  |
| FR-11 | Future scheduling engine                                                | Not implemented                  |
| FR-12 | Future resource optimization engine                                     | Not implemented                  |
| FR-13 | Future RAG pipeline                                                     | Not implemented                  |
| FR-14 | Future deviation analysis module                                        | Not implemented                  |
| FR-15 | Future recommendation engine                                            | Not implemented                  |
| FR-16 | Future domain rules engine                                              | Partial domain validation exists |
| FR-17 | api/system.py, health.py                                                | Automated and live checks passed |
| FR-18 | Future authentication module                                            | Not implemented                  |

## Proposed Acceptance Tests

| Requirement | Test Scenario                   | Expected Result                   |
| ----------- | ------------------------------- | --------------------------------- |
| FR-01       | Create valid goal               | Goal stored successfully          |
| FR-01       | Retrieve nonexistent goal       | Appropriate not-found response    |
| FR-05       | Generate valid structured plan  | Plan passes structural validation |
| FR-05       | Generate malformed plan         | Invalid plan rejected             |
| FR-06       | Complete an existing task       | Completion status updated         |
| FR-07       | Zero tasks                      | Progress equals zero              |
| FR-07       | One of four tasks completed     | Progress equals 25 percent        |
| FR-07       | All tasks completed             | Progress equals 100 percent       |
| FR-10       | Circular task dependency        | Cycle detected                    |
| FR-12       | Workload exceeds capacity       | Infeasibility reported            |
| FR-17       | Required dependencies available | Readiness returns HTTP 200        |
| FR-17       | Required dependency unavailable | Readiness returns HTTP 503        |
| FR-18       | Unauthorized access             | Access denied                     |

## Existing Verification Evidence

- Day 1: Manual AI planning execution succeeded.
- Day 2: PostgreSQL and Ollama connectivity verified.
- Day 2: Four mocked readiness scenarios passed.
- Day 3: Six automated test methods passed.
- Day 3: Three live system endpoints returned HTTP 200.
- Day 3: OpenAPI path specifications remained unchanged.

The HTTP 503 response was tested through mocked
function execution, not a live dependency outage.

## Verification Policy

- Implementation existence does not prove correctness.
- Planned tests must not be reported as passed.
- Requirements must be linked to verification evidence.
- Regression checks must follow architectural changes.
