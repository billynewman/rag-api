#!/bin/bash

# Configuration
RAG_DIR="/home/storm/workspaces/rag-api"
RAG_PORT=8080
WEBUI_PORT=3000
RAG_PID_FILE="/tmp/rag_api.pid"
WEBUI_PID_FILE="/tmp/open_webui.pid"

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

function start_rag() {
    echo -e "${YELLOW}Starting RAG API on port $RAG_PORT...${NC}"
    if [ -f "$RAG_PID_FILE" ] && kill -0 $(cat "$RAG_PID_FILE") 2>/dev/null; then
        echo -e "${RED}RAG API is already running (PID $(cat $RAG_PID_FILE))${NC}"
    else
        cd "$RAG_DIR"
        # Run in background, redirect logs
        nohup ./run.sh $RAG_PORT > server.log 2>&1 &
        echo $! > "$RAG_PID_FILE"
        echo -e "${GREEN}RAG API started (PID $(cat $RAG_PID_FILE))${NC}"
    fi
}

function start_webui() {
    echo -e "${YELLOW}Starting Open WebUI on port $WEBUI_PORT...${NC}"
    if [ -f "$WEBUI_PID_FILE" ] && kill -0 $(cat "$WEBUI_PID_FILE") 2>/dev/null; then
        echo -e "${RED}Open WebUI is already running (PID $(cat $WEBUI_PID_FILE))${NC}"
    else
        # Set environment variables for Open WebUI to talk to our RAG API
        export OPENAI_API_BASE_URLS="http://localhost:$RAG_PORT/v1"
        export OPENAI_API_KEYS="dummy"
        
        # Run in background
        nohup open-webui serve --port $WEBUI_PORT > "$RAG_DIR/open_webui.log" 2>&1 &
        echo $! > "$WEBUI_PID_FILE"
        echo -e "${GREEN}Open WebUI started (PID $(cat $WEBUI_PID_FILE))${NC}"
    fi
}

function stop_services() {
    echo -e "${YELLOW}Stopping services...${NC}"
    
    if [ -f "$WEBUI_PID_FILE" ]; then
        PID=$(cat "$WEBUI_PID_FILE")
        if kill -0 $PID 2>/dev/null; then
            kill $PID
            echo -e "${GREEN}Stopped Open WebUI (PID $PID)${NC}"
        fi
        rm "$WEBUI_PID_FILE"
    fi

    if [ -f "$RAG_PID_FILE" ]; then
        PID=$(cat "$RAG_PID_FILE")
        if kill -0 $PID 2>/dev/null; then
            kill $PID
            echo -e "${GREEN}Stopped RAG API (PID $PID)${NC}"
        fi
        rm "$RAG_PID_FILE"
    fi
}

function status() {
    echo -e "${YELLOW}Checking status...${NC}"
    
    if [ -f "$RAG_PID_FILE" ] && kill -0 $(cat "$RAG_PID_FILE") 2>/dev/null; then
        echo -e "RAG API: ${GREEN}Running${NC} (PID $(cat $RAG_PID_FILE)) Port: $RAG_PORT"
    else
        echo -e "RAG API: ${RED}Stopped${NC}"
    fi

    if [ -f "$WEBUI_PID_FILE" ] && kill -0 $(cat "$WEBUI_PID_FILE") 2>/dev/null; then
        echo -e "Open WebUI: ${GREEN}Running${NC} (PID $(cat $WEBUI_PID_FILE)) Port: $WEBUI_PORT"
    else
        echo -e "Open WebUI: ${RED}Stopped${NC}"
    fi
}

case "$1" in
    start)
        start_rag
        sleep 2
        start_webui
        ;;
    stop)
        stop_services
        ;;
    restart)
        stop_services
        sleep 2
        start_rag
        sleep 2
        start_webui
        ;;
    status)
        status
        ;;
    *)
        echo "Usage: $0 {start|stop|restart|status}"
        exit 1
        ;;
esac
