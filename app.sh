#!/bin/bash
# The S2I Python image runs this file to start the app.
exec uvicorn app.main:app --host 0.0.0.0 --port 8080
