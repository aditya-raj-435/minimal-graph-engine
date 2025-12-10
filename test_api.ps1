# PowerShell script to test the Graph Engine API

$baseUrl = "http://localhost:8000"

Write-Host "=" * 60
Write-Host "Testing Graph Engine API"
Write-Host "=" * 60

# Step 1: Get sample graph ID
Write-Host "`n1. Getting sample graph ID..."
$response = Invoke-RestMethod -Uri "$baseUrl/graph/sample" -Method Get
$graphId = $response.graph_id
Write-Host "   Graph ID: $graphId"

# Step 2: Run the workflow
Write-Host "`n2. Running workflow..."
$runRequest = @{
    graph_id = $graphId
    initial_state = @{
        code = "def hello():`n    print('world')`n    x = 1 + 2 + 3 + 4 + 5 + 6 + 7 + 8 + 9 + 10 + 11 + 12 + 13 + 14 + 15 + 16 + 17 + 18 + 19 + 20"
        quality_threshold = 0.7
    }
} | ConvertTo-Json -Depth 10

$runResponse = Invoke-RestMethod -Uri "$baseUrl/graph/run" -Method Post -Body $runRequest -ContentType "application/json"
$runId = $runResponse.run_id

Write-Host "   Run ID: $runId"
Write-Host "   Status: $($runResponse.status)"
Write-Host "   Quality Score: $($runResponse.final_state.quality_score)"
Write-Host "   Issues Detected: $($runResponse.final_state.issue_count)"

# Step 3: Get run state
Write-Host "`n3. Getting run state..."
$stateResponse = Invoke-RestMethod -Uri "$baseUrl/graph/state/$runId" -Method Get
Write-Host "   Status: $($stateResponse.status)"
Write-Host "   Execution steps: $($stateResponse.execution_log.Count)"

Write-Host "`nDone!"

