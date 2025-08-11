SHELL := /bin/bash

.PHONY: help install deploy run-api run-worker up down status health camunda-up-min camunda-down-min

help:
	@echo "📋 make commands:"
	@echo "  make install                # venv + deps"
	@echo "  make deploy                 # deploy BPMN"
	@echo "  make camunda-up-min    # Start Docker Containers"
	@echo "  make camunda-down-min    # Stop Docker Containers"
	@echo "  make run-api                # foreground API"
	@echo "  make run-worker             # foreground worker"
	@echo "  make up                     # API+worker bg"
	@echo "  make down                   # stop bg"
	@echo "  make status                 # status"
	@echo "  make health                 # curl /health"


install:
	./scripts/poc.sh install

deploy:
	./scripts/poc.sh deploy

run-api:
	./scripts/poc.sh run-api

run-worker:
	./scripts/poc.sh run-worker

up:
	./scripts/poc.sh up

down:
	./scripts/poc.sh down

status:
	./scripts/poc.sh status

health:
	./scripts/poc.sh health

camunda-up-min:
	./scripts/poc.sh camunda-up-min

camunda-down-min:
	./scripts/poc.sh camunda-down-min


