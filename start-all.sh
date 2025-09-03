#!/bin/bash
# Master Start Script - Wufeng Lin Family Search System
echo "🏛️ Starting Wufeng Lin Family Search System..."
echo "=================================================="

# Function to start a service in background
start_service() {
    local service_name=$1
    local service_dir=$2
    local port=$3
    
    echo "🚀 Starting $service_name on port $port..."
    cd "$service_dir"
    ./start.sh &
    local pid=$!
    echo "✅ $service_name started (PID: $pid)"
    cd ..
}

# Start all services
start_service "Data Pipeline" "pipeline" "3000"
sleep 2

start_service "API Backend" "backend" "8080"
sleep 2

start_service "Web Frontend" "frontend" "3002"
sleep 2

echo ""
echo "🌟 All services started successfully!"
echo "=================================================="
echo "📊 Pipeline UI:   http://localhost:3000"
echo "🚀 API Backend:   http://localhost:8080"
echo "⚡ Web Frontend:  http://localhost:3002"
echo "=================================================="
echo ""
echo "Press Ctrl+C to stop all services"

# Wait for user interrupt
wait
