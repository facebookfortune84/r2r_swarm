# Realms2Riches Swarm - Full Stack Launcher

Write-Host "Starting Realms2Riches Swarm Stack..." -ForegroundColor Cyan

# 1. Load Environment Variables
if (Test-Path ".env.prod") {
    Write-Host "Loading .env.prod..."
    Get-Content .env.prod | ForEach-Object {
        if ($_ -match "^(?<name>[^#=]+)=(?<value>.*)$") {
            [Environment]::SetEnvironmentVariable($Matches.name.Trim(), $Matches.value.Trim(), "Process")
        }
    }
} else {
    Write-Warning ".env.prod not found. Ensure environment variables are set."
}

# 2. Start Docker Services
Write-Host "Spinning up Docker infrastructure (Postgres, Redis, Chroma, Cores, Proxy)..."
docker-compose -f backend/infra/docker-compose.yml up -d --build

# 3. Initialize/Repair Backend
Write-Host "Running Backend Self-Healing/Repair (Migrations & Seeding)..."
# We run this through the core_primary container to ensure it has DB access
docker-compose -f backend/infra/docker-compose.yml exec -T core_primary python backend/shared/self_healing/repair.py

# 4. Start Frontends
Write-Host "Starting Marketing Site (Next.js) on http://localhost:3000..."
Start-Process -NoNewWindow -FilePath "npm" -ArgumentList "run dev -- -p 3000" -WorkingDirectory "frontend/marketing-site"

Write-Host "Starting App Dashboard (Next.js) on http://localhost:3001..."
Start-Process -NoNewWindow -FilePath "npm" -ArgumentList "run dev -- -p 3001" -WorkingDirectory "frontend/app-dashboard"

# 5. Wait and Run Health Check
Write-Host "`nWaiting for services to settle (10s)..."
Start-Sleep -Seconds 10
python scripts/healthcheck_backend.py

Write-Host "`nStack is live!" -ForegroundColor Green
Write-Host "-------------------------------------------"
Write-Host "Marketing Site:   http://localhost:3000"
Write-Host "App Dashboard:    http://localhost:3001"
Write-Host "API Gateway (LB): http://localhost:80"
Write-Host "Primary Core API: http://localhost:8001"
Write-Host "Secondary Core:   http://localhost:8002"
Write-Host "-------------------------------------------"
Write-Host "`nUse 'docker-compose -f backend/infra/docker-compose.yml logs -f' to watch backend logs."
