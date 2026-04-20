# Demo scenarios

## Scenario 1: Direct reuse

1. Open `New Request`
2. Use a request like branch policy question handling
3. Run the primary recommendation
4. Show that a knowledge/RAG solution ranks first
5. Accept the recommendation
6. Show that the request is linked to the solution and the solution history is enriched

## Scenario 2: Reject and collaborate

1. Submit a request that needs OCR plus workflow coordination
2. Show that OCR ranks highly in the first pass
3. Reject the primary recommendation
4. Enter the missing capability explicitly:
   `Need missing-document coordination and workflow orchestration`
5. Show the second-pass run
6. Walk through the gap analysis and collaboration suggestion

## Scenario 3: Platform capability reuse

1. Submit a request for on-prem LLM hosting support
2. Show that the on-prem deployment kit is retrieved
3. Explain that the platform inventories broad reusable capabilities, not only end-user models

## Scenario 4: New development candidate

1. Submit a request with a capability profile not covered well in the seed inventory
2. Reject the top recommendation and add a specific missing capability
3. Show that second-pass candidates remain weak
4. Show the final label `create_new_solution`
