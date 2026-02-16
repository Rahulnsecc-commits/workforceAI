#!/bin/bash

# Create complete directory structure
mkdir -p web/assets/{css,js/views,js/components,img}
mkdir -p services/{api,optimizer,forecasting,policy_rag,nemotron_agent}
mkdir -p services/api/app/{routers,schemas,db,utils}
mkdir -p services/optimizer/optimizer/{constraints,validate,tests}
mkdir -p services/forecasting/forecasting
mkdir -p services/policy_rag/rag
mkdir -p services/nemotron_agent/agent/{prompts,schemas}
mkdir -p docs
mkdir -p data/demo/policies
mkdir -p infra/{gcp/cloudrun,scripts,db}

echo "Directory structure created successfully"
