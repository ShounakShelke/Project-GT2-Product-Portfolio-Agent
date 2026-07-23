# Project Index

## Dependency Graph
```mermaid
graph TD;
    audit_runner_py --> asyncio;
    audit_runner_py --> sys;
    audit_runner_py --> os;
    audit_runner_py --> tests_test_universal_recovery_report;
    audit_runner_py --> traceback;
    gen_portfolios_py --> asyncio;
    gen_portfolios_py --> traceback;
    gen_portfolios_py --> os;
    gen_portfolios_py --> datetime;
    gen_portfolios_py --> app_services_portfolio_intelligence;
    env_py --> logging_config;
    env_py --> alembic;
    env_py --> sqlalchemy;
    env_py --> app_core_config;
    env_py --> app_core_database;
    env_py --> app_models;
    env_py --> asyncio;
    env_py --> sqlalchemy_ext_asyncio;
    0001_initial_py --> alembic;
    0001_initial_py --> sqlalchemy;
    0002_add_normalized_category_fields_py --> alembic;
    0002_add_normalized_category_fields_py --> sqlalchemy;
    main_py --> contextlib;
    main_py --> fastapi;
    main_py --> fastapi_middleware_cors;
    main_py --> app_api_routes;
    main_py --> app_core_config;
    main_py --> app_core_database;
    competitive_analysis_py --> __future__;
    competitive_analysis_py --> app_schemas_research;
    conflict_resolution_py --> dataclasses;
    conflict_resolution_py --> datetime;
    conflict_resolution_py --> app_schemas_research;
    crawler_agent_py --> asyncio;
    crawler_agent_py --> crawlee_crawlers;
    crawler_agent_py --> typing;
    decision_py --> __future__;
    decision_py --> app_schemas_research;
    discovery_py --> app_schemas_enums;
    discovery_py --> app_schemas_research;
    discovery_py --> app_services_catalog;
    discovery_py --> app_services_oem_registry;
    discovery_py --> app_services_registry_evidence;
    extraction_py --> app_schemas_research;
    extraction_py --> app_services_catalog;
    gvw_recovery_py --> json;
    gvw_recovery_py --> re;
    gvw_recovery_py --> httpx;
    gvw_recovery_py --> app_core_config;
    gvw_recovery_py --> app_schemas_research;
    image_agents_py --> pathlib;
    image_agents_py --> app_schemas_research;
    image_agents_py --> app_services_image_intelligence;
    oem_discovery_agent_py --> collections;
    oem_discovery_agent_py --> dataclasses;
    oem_discovery_agent_py --> datetime;
    oem_discovery_agent_py --> urllib_parse;
    oem_discovery_agent_py --> httpx;
    oem_discovery_agent_py --> bs4;
    oem_discovery_agent_py --> app_services_oem_coverage;
    oem_discovery_agent_py --> app_services_oem_registry;
    planner_py --> __future__;
    planner_py --> app_schemas_enums;
    planner_py --> app_schemas_research;
    portfolio_v2_agent_py --> typing;
    portfolio_v2_agent_py --> sqlalchemy_ext_asyncio;
    portfolio_v2_agent_py --> app_agents_research_agent;
    portfolio_v2_agent_py --> app_schemas_research;
    procurement_analysis_py --> __future__;
    procurement_analysis_py --> app_schemas_research;
    product_validation_py --> re;
    product_validation_py --> app_schemas_research;
    query_router_py --> app_schemas_enums;
    query_router_py --> app_schemas_research;
    query_router_py --> app_services_oem_registry;
    query_router_py --> re;
    reader_py --> re;
    reader_py --> os;
    reader_py --> pathlib;
    reader_py --> httpx;
    reader_py --> bs4;
    reader_py --> app_core_config;
    reader_py --> app_schemas_research;
    reader_py --> fitz;
    recovery_py --> __future__;
    recovery_py --> re;
    recovery_py --> app_schemas_research;
    report_agent_py --> collections;
    report_agent_py --> app_schemas_enums;
    report_agent_py --> app_schemas_research;
    report_agent_py --> app_services_catalog;
    response_style_py --> app_schemas_enums;
    response_style_py --> app_schemas_research;
    upcoming_model_py --> re;
    upcoming_model_py --> app_schemas_research;
    validation_py --> re;
    validation_py --> urllib_parse;
    validation_py --> app_agents_product_validation;
    validation_py --> app_schemas_enums;
    validation_py --> app_schemas_research;
    validation_py --> app_services_oem_registry;
    validation_py --> app_services_zero_placeholder_policy;
    routes_py --> collections_abc;
    routes_py --> fastapi;
    routes_py --> fastapi_responses;
    routes_py --> pydantic;
    routes_py --> sqlalchemy_ext_asyncio;
    routes_py --> app_agents_research_agent;
    routes_py --> app_agents_discovery;
    routes_py --> app_agents_extraction;
    routes_py --> app_agents_query_router;
    routes_py --> app_agents_reader;
    routes_py --> app_agents_validation;
    routes_py --> app_core_database;
    routes_py --> app_ingestion_pipeline_runner;
    routes_py --> app_ingestion_scheduler;
    routes_py --> app_repositories_knowledge_repository;
    routes_py --> app_retrieval_hybrid_retrieval;
    routes_py --> app_schemas_enums;
    routes_py --> app_schemas_research;
    routes_py --> app_core_config;
    routes_py --> app_services_portfolio_docx;
    routes_py --> app_services_portfolio_intelligence;
    routes_py --> app_services_testing_docx;
    routes_py --> app_services_catalog;
    routes_py --> app_services_knowledge_graph;
    routes_py --> app_services_oem_coverage;
    routes_py --> app_services_oem_registry;
    routes_py --> app_services_product_registry;
    routes_py --> app_vector_vector_service;
    routes_py --> app_services_graph_service;
    routes_py --> app_services_graph_repository;
    routes_py --> app_services_graph_sync;
    routes_py --> app_services_oem_registry;
    chatbot_manager_py --> os;
    chatbot_manager_py --> datetime;
    chatbot_manager_py --> typing;
    chatbot_manager_py --> sqlalchemy_ext_asyncio;
    chatbot_manager_py --> app_agents_portfolio_v2_agent;
    chatbot_manager_py --> app_agents_research_agent;
    chatbot_manager_py --> app_schemas_research;
    chatbot_manager_py --> app_core_config;
    config_py --> functools;
    config_py --> os;
    config_py --> pydantic;
    config_py --> pydantic_settings;
    database_py --> collections_abc;
    database_py --> sqlalchemy_ext_asyncio;
    database_py --> sqlalchemy;
    database_py --> sqlalchemy_orm;
    database_py --> app_core_config;
    database_py --> app_models_knowledge;
    crawler_py --> hashlib;
    crawler_py --> typing;
    crawler_py --> crawlee_beautifulsoup_crawler;
    crawler_py --> logging;
    source_loader_py --> json;
    source_loader_py --> os;
    source_loader_py --> typing;
    source_loader_py --> pydantic;
    __init___py --> app_extractors_source_adapters;
    framework_py --> dataclasses;
    framework_py --> datetime;
    framework_py --> hashlib;
    framework_py --> app_schemas_research;
    pipeline_runner_py --> dataclasses;
    pipeline_runner_py --> app_agents_discovery;
    pipeline_runner_py --> app_agents_extraction;
    pipeline_runner_py --> app_agents_reader;
    pipeline_runner_py --> app_agents_validation;
    pipeline_runner_py --> app_ingestion_framework;
    pipeline_runner_py --> app_schemas_enums;
    pipeline_runner_py --> app_schemas_research;
    pipeline_runner_py --> app_services_knowledge_graph;
    pipeline_runner_py --> app_services_oem_registry;
    pipeline_runner_py --> app_services_product_registry;
    pipeline_runner_py --> app_services_storage_service;
    pipeline_runner_py --> sqlalchemy_ext_asyncio;
    pipeline_runner_py --> app_vector_vector_service;
    scheduler_py --> dataclasses;
    scheduler_py --> datetime;
    scheduler_py --> app_services_oem_coverage;
    knowledge_py --> datetime;
    knowledge_py --> uuid;
    knowledge_py --> sqlalchemy;
    knowledge_py --> sqlalchemy_orm;
    knowledge_py --> app_core_database;
    graph_scheduler_py --> asyncio;
    graph_scheduler_py --> logging;
    graph_scheduler_py --> collections_abc;
    graph_scheduler_py --> dataclasses;
    graph_scheduler_py --> app_pipelines_relationship_updater;
    graph_scheduler_py --> app_pipelines_sync_pipeline;
    graph_scheduler_py --> app_services_graph_ingestion;
    ingest_pipeline_py --> pathlib;
    ingest_pipeline_py --> typing;
    ingest_pipeline_py --> app_services_graph_ingestion;
    relationship_updater_py --> app_services_graph_sync;
    sync_pipeline_py --> pathlib;
    sync_pipeline_py --> app_services_graph_ingestion;
    sync_pipeline_py --> app_services_graph_sync;
    __init___py --> app_pipelines_graph_scheduler;
    __init___py --> app_pipelines_ingest_pipeline;
    __init___py --> app_pipelines_relationship_updater;
    __init___py --> app_pipelines_sync_pipeline;
    context_builder_py --> dataclasses;
    context_builder_py --> typing;
    entity_extractor_py --> re;
    entity_extractor_py --> dataclasses;
    graph_query_engine_py --> dataclasses;
    graph_query_engine_py --> typing;
    graph_query_engine_py --> app_rag_entity_extractor;
    graph_query_engine_py --> app_services_graph_retriever;
    graph_rag_py --> dataclasses;
    graph_rag_py --> typing;
    graph_rag_py --> app_rag_context_builder;
    graph_rag_py --> app_rag_entity_extractor;
    graph_rag_py --> app_rag_graph_query_engine;
    __init___py --> app_rag_context_builder;
    __init___py --> app_rag_entity_extractor;
    __init___py --> app_rag_graph_query_engine;
    __init___py --> app_rag_graph_rag;
    knowledge_repository_py --> json;
    knowledge_repository_py --> sqlalchemy;
    knowledge_repository_py --> sqlalchemy_ext_asyncio;
    knowledge_repository_py --> app_models_knowledge;
    knowledge_repository_py --> app_schemas_research;
    knowledge_repository_py --> app_services_product_registry;
    hybrid_retrieval_py --> dataclasses;
    hybrid_retrieval_py --> app_schemas_enums;
    hybrid_retrieval_py --> app_schemas_research;
    hybrid_retrieval_py --> app_services_knowledge_graph;
    hybrid_retrieval_py --> app_vector_vector_service;
    hybrid_retrieval_py --> re;
    extracted_product_py --> __future__;
    extracted_product_py --> dataclasses;
    extracted_product_py --> app_schemas_enums;
    research_py --> datetime;
    research_py --> typing;
    research_py --> uuid;
    research_py --> pydantic;
    research_py --> app_schemas_enums;
    catalog_py --> app_schemas_enums;
    catalog_py --> app_schemas_research;
    catalog_py --> app_services_registry_evidence;
    comparative_intelligence_py --> collections;
    comparative_intelligence_py --> dataclasses;
    comparative_intelligence_py --> typing;
    graph_ingestion_py --> csv;
    graph_ingestion_py --> hashlib;
    graph_ingestion_py --> json;
    graph_ingestion_py --> re;
    graph_ingestion_py --> dataclasses;
    graph_ingestion_py --> pathlib;
    graph_ingestion_py --> typing;
    graph_ingestion_py --> app_services_graph_repository;
    graph_repository_py --> typing;
    graph_repository_py --> app_services_graph_service;
    graph_retriever_py --> dataclasses;
    graph_retriever_py --> typing;
    graph_retriever_py --> app_core_config;
    graph_retriever_py --> app_services_graph_repository;
    graph_service_py --> asyncio;
    graph_service_py --> logging;
    graph_service_py --> time;
    graph_service_py --> collections;
    graph_service_py --> collections_abc;
    graph_service_py --> dataclasses;
    graph_service_py --> typing;
    graph_service_py --> app_core_config;
    graph_service_py --> neo4j;
    graph_service_py --> neo4j_exceptions;
    graph_sync_py --> hashlib;
    graph_sync_py --> json;
    graph_sync_py --> datetime;
    graph_sync_py --> pathlib;
    graph_sync_py --> typing;
    graph_sync_py --> app_core_config;
    graph_sync_py --> app_services_graph_ingestion;
    image_intelligence_py --> base64;
    image_intelligence_py --> os;
    image_intelligence_py --> re;
    image_intelligence_py --> dataclasses;
    image_intelligence_py --> io;
    image_intelligence_py --> pathlib;
    image_intelligence_py --> urllib_parse;
    image_intelligence_py --> httpx;
    image_intelligence_py --> PIL;
    image_intelligence_py --> app_core_config;
    image_intelligence_py --> app_schemas_research;
    knowledge_graph_py --> dataclasses;
    knowledge_graph_py --> typing;
    knowledge_graph_py --> app_schemas_enums;
    knowledge_graph_py --> app_schemas_research;
    knowledge_graph_py --> re;
    live_research_py --> os;
    live_research_py --> dataclasses;
    live_research_py --> urllib_parse;
    live_research_py --> httpx;
    live_research_py --> app_core_config;
    live_research_py --> app_schemas_enums;
    live_research_py --> app_schemas_research;
    oem_coverage_py --> dataclasses;
    oem_coverage_py --> datetime;
    oem_coverage_py --> json;
    oem_coverage_py --> pathlib;
    oem_coverage_py --> app_core_config;
    oem_coverage_py --> app_schemas_enums;
    oem_coverage_py --> app_services_catalog;
    oem_coverage_py --> app_services_oem_registry;
    oem_coverage_py --> app_services_registry_evidence;
    oem_registry_py --> json;
    oem_registry_py --> dataclasses;
    oem_registry_py --> functools;
    oem_registry_py --> pathlib;
    oem_router_py --> __future__;
    oem_router_py --> logging;
    oem_router_py --> app_schemas_research;
    oem_router_py --> app_services_agents_dynamic_research_agent;
    oem_router_py --> app_services_agents_tata_specialized_agent;
    placeholder_number_extractor_py --> re;
    portfolio_analysis_py --> collections;
    portfolio_analysis_py --> dataclasses;
    portfolio_analysis_py --> typing;
    portfolio_docx_py --> json;
    portfolio_docx_py --> re;
    portfolio_docx_py --> datetime;
    portfolio_docx_py --> io;
    portfolio_docx_py --> pathlib;
    portfolio_docx_py --> tempfile;
    portfolio_docx_py --> urllib_parse;
    portfolio_docx_py --> uuid;
    portfolio_docx_py --> zipfile;
    portfolio_docx_py --> httpx;
    portfolio_docx_py --> docx;
    portfolio_docx_py --> docx_enum_table;
    portfolio_docx_py --> docx_enum_text;
    portfolio_docx_py --> docx_shared;
    portfolio_docx_py --> PIL;
    portfolio_docx_py --> sqlalchemy_ext_asyncio;
    portfolio_docx_py --> app_core_config;
    portfolio_docx_py --> app_schemas_research;
    portfolio_docx_py --> app_services_image_intelligence;
    portfolio_docx_py --> app_services_portfolio_intelligence;
    portfolio_docx_py --> app_services_zero_placeholder_policy;
    product_registry_py --> collections;
    product_registry_py --> json;
    product_registry_py --> datetime;
    product_registry_py --> sqlalchemy;
    product_registry_py --> sqlalchemy_ext_asyncio;
    product_registry_py --> app_models_knowledge;
    product_registry_py --> app_schemas_enums;
    product_registry_py --> app_schemas_research;
    product_registry_py --> app_services_oem_registry;
    range_formatter_py --> re;
    range_formatter_py --> app_services_zero_placeholder_policy;
    registry_evidence_py --> app_schemas_enums;
    registry_evidence_py --> app_schemas_research;
    registry_evidence_py --> app_services_oem_registry;
    source_cache_py --> json;
    source_cache_py --> pathlib;
    source_cache_py --> typing;
    source_cache_py --> pydantic;
    storage_service_py --> json;
    storage_service_py --> re;
    storage_service_py --> pathlib;
    storage_service_py --> app_core_config;
    storage_service_py --> app_ingestion_framework;
    storage_service_py --> app_schemas_research;
    synchronization_py --> typing;
    synchronization_py --> app_schemas_research;
    sync_service_py --> typing;
    sync_service_py --> logging;
    sync_service_py --> app_extractors_source_loader;
    sync_service_py --> app_extractors_crawler;
    testing_docx_py --> json;
    testing_docx_py --> re;
    testing_docx_py --> datetime;
    testing_docx_py --> pathlib;
    testing_docx_py --> uuid;
    testing_docx_py --> docx;
    testing_docx_py --> docx_enum_text;
    testing_docx_py --> docx_shared;
    testing_docx_py --> sqlalchemy_ext_asyncio;
    testing_docx_py --> app_core_config;
    testing_docx_py --> app_schemas_research;
    testing_docx_py --> app_services_portfolio_docx;
    testing_docx_py --> app_services_portfolio_intelligence;
    zero_placeholder_policy_py --> enum;
    zero_placeholder_policy_py --> re;
    dynamic_research_agent_py --> __future__;
    dynamic_research_agent_py --> json;
    dynamic_research_agent_py --> logging;
    dynamic_research_agent_py --> os;
    dynamic_research_agent_py --> re;
    dynamic_research_agent_py --> typing;
    dynamic_research_agent_py --> app_schemas_enums;
    dynamic_research_agent_py --> app_schemas_research;
    dynamic_research_agent_py --> app_services_zero_placeholder_policy;
    dynamic_research_agent_py --> app_services_portfolio_intelligence;
    dynamic_research_agent_py --> httpx;
    dynamic_research_agent_py --> app_agents_reader;
    dynamic_research_agent_py --> app_agents_extraction;
    dynamic_research_agent_py --> app_agents_validation;
    dynamic_research_agent_py --> app_agents_query_router;
    tata_specialized_agent_py --> __future__;
    tata_specialized_agent_py --> json;
    tata_specialized_agent_py --> logging;
    tata_specialized_agent_py --> os;
    tata_specialized_agent_py --> re;
    tata_specialized_agent_py --> typing;
    tata_specialized_agent_py --> app_schemas_enums;
    tata_specialized_agent_py --> app_schemas_research;
    tata_specialized_agent_py --> app_services_zero_placeholder_policy;
    tata_specialized_agent_py --> app_services_agents_dynamic_research_agent;
    enhanced_pipeline_py --> __future__;
    enhanced_pipeline_py --> asyncio;
    enhanced_pipeline_py --> json;
    enhanced_pipeline_py --> logging;
    enhanced_pipeline_py --> os;
    enhanced_pipeline_py --> re;
    enhanced_pipeline_py --> dataclasses;
    enhanced_pipeline_py --> typing;
    enhanced_pipeline_py --> app_schemas_research;
    enhanced_pipeline_py --> app_core_config;
    enhanced_pipeline_py --> httpx;
    enhanced_pipeline_py --> app_core_config;
    enhanced_pipeline_py --> httpx;
    enhanced_pipeline_py --> httpx;
    pipeline_py --> asyncio;
    pipeline_py --> typing;
    pipeline_py --> app_services_recovery_agents_payload_agent;
    pipeline_py --> app_services_recovery_agents_gvw_agent;
    pipeline_py --> app_services_recovery_agents_passenger_agent;
    pipeline_py --> app_services_recovery_agents_price_agent;
    pipeline_py --> app_services_recovery_agents_application_agent;
    pipeline_py --> app_services_recovery_agents_range_agent;
    pipeline_py --> app_services_recovery_agents_upcoming_agent;
    application_agent_py --> typing;
    application_agent_py --> app_services_recovery_agents_base;
    base_py --> abc;
    base_py --> dataclasses;
    base_py --> typing;
    gvw_agent_py --> typing;
    gvw_agent_py --> app_services_recovery_agents_base;
    passenger_agent_py --> typing;
    passenger_agent_py --> app_services_recovery_agents_base;
    payload_agent_py --> typing;
    payload_agent_py --> re;
    payload_agent_py --> app_services_recovery_agents_base;
    payload_agent_py --> app_utils_scraper_utils;
    price_agent_py --> typing;
    price_agent_py --> app_services_recovery_agents_base;
    range_agent_py --> typing;
    range_agent_py --> app_services_recovery_agents_base;
    upcoming_agent_py --> typing;
    upcoming_agent_py --> app_services_recovery_agents_base;
    validity_tester_py --> typing;
    scraper_utils_py --> typing;
    scraper_utils_py --> asyncio;
    scraper_utils_py --> app_services_live_research;
    scraper_utils_py --> app_agents_reader;
    validity_tester_py --> __future__;
    validity_tester_py --> re;
    validity_tester_py --> logging;
    validity_tester_py --> dataclasses;
    validity_tester_py --> enum;
    validity_tester_py --> typing;
    validity_tester_py --> app_schemas_research;
    vector_service_py --> hashlib;
    vector_service_py --> math;
    test_queries_py --> app_orchestrator;
    test_queries_py --> app_logger;
    deep_research_agent_py --> json;
    deep_research_agent_py --> os;
    deep_research_agent_py --> app_logger;
    deep_research_agent_py --> services_llm_manager;
    deep_research_agent_py --> services_crawler_service;
    formatter_agent_py --> json;
    formatter_agent_py --> app_logger;
    formatter_agent_py --> services_llm_manager;
    kg_agent_py --> app_logger;
    portfolio_agent_py --> app_logger;
    query_planner_py --> app_logger;
    research_agent_py --> app_logger;
    retrieval_agent_py --> app_logger;
    validation_agent_py --> app_logger;
    api_py --> fastapi;
    api_py --> pydantic;
    api_py --> backend_Chatbot_v2_app_logger;
    api_py --> backend_Chatbot_v2_app_orchestrator;
    logger_py --> sys;
    logger_py --> os;
    logger_py --> logging;
    main_py --> os;
    main_py --> sys;
    main_py --> pathlib;
    main_py --> dotenv;
    main_py --> app_logger;
    main_py --> core_pipelines_rag_pipeline;
    main_py --> services_llm_manager;
    rag_pipeline_py --> time;
    rag_pipeline_py --> backend_Chatbot_v2_app_logger;
    rag_pipeline_py --> backend_Chatbot_v2_services_intent_classifier;
    rag_pipeline_py --> backend_Chatbot_v2_services_entity_extractor;
    rag_pipeline_py --> backend_Chatbot_v2_services_query_router;
    rag_pipeline_py --> backend_Chatbot_v2_services_json_kg_service;
    rag_pipeline_py --> backend_Chatbot_v2_services_sqlite_service;
    rag_pipeline_py --> backend_Chatbot_v2_services_neo4j_service;
    rag_pipeline_py --> backend_Chatbot_v2_services_vector_service;
    rag_pipeline_py --> backend_Chatbot_v2_services_crawler_service;
    rag_pipeline_py --> backend_Chatbot_v2_agents_formatter_agent;
    rag_pipeline_py --> backend_Chatbot_v2_services_llm_manager;
    retrieval_pipeline_py --> app_logger;
    retrieval_pipeline_py --> agents_research_agent;
    retrieval_pipeline_py --> agents_kg_agent;
    retrieval_pipeline_py --> agents_retrieval_agent;
    retrieval_pipeline_py --> services_crawler_service;
    retrieval_pipeline_py --> services_scraper_service;
    retrieval_pipeline_py --> services_json_kg_service;
    retrieval_pipeline_py --> services_neo4j_service;
    retrieval_pipeline_py --> services_vector_service;
    retrieval_pipeline_py --> services_sqlite_service;
    populate_kb_py --> json;
    populate_kb_py --> os;
    populate_kb_py --> sys;
    populate_kb_py --> app_logger;
    populate_kb_py --> agents_deep_research_agent;
    populate_kb_py --> services_json_kg_service;
    populate_kb_py --> services_sqlite_service;
    populate_kb_py --> services_neo4j_service;
    scaffold_chatbot_py --> os;
    scaffold_chatbot_py --> shutil;
    scaffold_chatbot_py --> json;
    answer_planner_py --> typing;
    context_deduplicator_py --> typing;
    context_deduplicator_py --> hashlib;
    context_ranker_py --> typing;
    crawler_service_py --> app_logger;
    crawler_service_py --> time;
    crawler_service_py --> os;
    crawler_service_py --> requests;
    entity_extractor_py --> json;
    entity_extractor_py --> os;
    entity_extractor_py --> re;
    fact_validator_py --> typing;
    intent_classifier_py --> services_llm_manager;
    intent_classifier_py --> app_logger;
    json_kg_service_py --> json;
    json_kg_service_py --> os;
    json_kg_service_py --> app_logger;
    llm_manager_py --> os;
    llm_manager_py --> abc;
    llm_manager_py --> dotenv;
    llm_manager_py --> app_logger;
    llm_manager_py --> openai;
    llm_manager_py --> google;
    neo4j_service_py --> os;
    neo4j_service_py --> json;
    neo4j_service_py --> time;
    neo4j_service_py --> neo4j;
    neo4j_service_py --> app_logger;
    reasoning_engine_py --> typing;
    recommendation_engine_v2_py --> typing;
    response_generator_py --> typing;
    scraper_service_py --> app_logger;
    self_checker_py --> typing;
    sqlite_service_py --> sqlite3;
    sqlite_service_py --> app_logger;
    vector_service_py --> app_logger;
    config_py --> os;
    crawler_py --> requests;
    crawler_py --> bs4;
    crawler_py --> kg_manager;
    crawler_py --> config;
    crawler_py --> json;
    crawler_py --> google_generativeai;
    kg_manager_py --> json;
    kg_manager_py --> sqlite3;
    kg_manager_py --> hashlib;
    kg_manager_py --> neo4j;
    kg_manager_py --> config;
    kg_manager_py --> os;
    main_py --> schedule;
    main_py --> time;
    main_py --> kg_manager;
    main_py --> crawler;
    main_py --> config;
    draf_ingestion_pipeline_py --> __future__;
    draf_ingestion_pipeline_py --> argparse;
    draf_ingestion_pipeline_py --> asyncio;
    draf_ingestion_pipeline_py --> hashlib;
    draf_ingestion_pipeline_py --> json;
    draf_ingestion_pipeline_py --> math;
    draf_ingestion_pipeline_py --> re;
    draf_ingestion_pipeline_py --> sqlite3;
    draf_ingestion_pipeline_py --> time;
    draf_ingestion_pipeline_py --> dataclasses;
    draf_ingestion_pipeline_py --> datetime;
    draf_ingestion_pipeline_py --> pathlib;
    draf_ingestion_pipeline_py --> typing;
    draf_ingestion_pipeline_py --> urllib_parse;
    draf_ingestion_pipeline_py --> httpx;
    draf_ingestion_pipeline_py --> bs4;
    draf_ingestion_pipeline_py --> os;
    draf_ingestion_pipeline_py --> fitz;
    draf_ingestion_pipeline_py --> sentence_transformers;
    image_validator_py --> asyncio;
    image_validator_py --> httpx;
    image_validator_py --> json;
    image_validator_py --> sqlite3;
    image_validator_py --> pathlib;
    image_validator_py --> urllib_parse;
    oem_test_suite_py --> asyncio;
    oem_test_suite_py --> app_services_testing_docx;
    oem_test_suite_py --> app_schemas_research;
    oem_test_suite_py --> app_core_database;
    test_api_py --> asyncio;
    test_api_py --> fastapi_testclient;
    test_api_py --> app_agents_discovery;
    test_api_py --> app_agents_extraction;
    test_api_py --> app_agents_query_router;
    test_api_py --> app_agents_reader;
    test_api_py --> app_agents_validation;
    test_api_py --> app_core_database;
    test_api_py --> app_main;
    test_api_py --> app_schemas_enums;
    test_api_py --> app_services_portfolio_intelligence;
    test_api_py --> app_services_product_registry;
    test_discovery_py --> app_agents_discovery;
    test_discovery_py --> app_agents_extraction;
    test_discovery_py --> app_agents_query_router;
    test_discovery_py --> app_agents_reader;
    test_discovery_py --> app_schemas_enums;
    test_discovery_py --> asyncio;
    test_docx_portfolio_completeness_py --> pathlib;
    test_dynamic_discovery_py --> pytest;
    test_dynamic_discovery_py --> app_extractors_source_adapters;
    test_dynamic_discovery_py --> app_services_source_cache;
    test_dynamic_discovery_py --> tempfile;
    test_dynamic_discovery_py --> os;
    test_dynamic_discovery_py --> app_schemas_research;
    test_dynamic_discovery_py --> app_schemas_enums;
    test_evidence_reporting_py --> asyncio;
    test_evidence_reporting_py --> app_agents_extraction;
    test_evidence_reporting_py --> app_agents_query_router;
    test_evidence_reporting_py --> app_agents_report_agent;
    test_evidence_reporting_py --> app_agents_validation;
    test_evidence_reporting_py --> app_schemas_research;
    test_evidence_reporting_py --> app_services_catalog;
    test_platform_architecture_py --> asyncio;
    test_platform_architecture_py --> app_agents_extraction;
    test_platform_architecture_py --> app_agents_oem_discovery_agent;
    test_platform_architecture_py --> app_agents_query_router;
    test_platform_architecture_py --> app_agents_validation;
    test_platform_architecture_py --> app_ingestion_scheduler;
    test_platform_architecture_py --> app_ingestion_framework;
    test_platform_architecture_py --> app_retrieval_hybrid_retrieval;
    test_platform_architecture_py --> app_schemas_research;
    test_platform_architecture_py --> app_services_catalog;
    test_platform_architecture_py --> app_services_knowledge_graph;
    test_platform_architecture_py --> app_services_oem_coverage;
    test_platform_architecture_py --> app_services_oem_registry;
    test_platform_architecture_py --> scripts_draf_ingestion_pipeline;
    test_platform_architecture_py --> app_vector_vector_service;
    test_portfolio_docx_py --> json;
    test_portfolio_docx_py --> docx;
    test_portfolio_docx_py --> PIL;
    test_portfolio_docx_py --> app_core_config;
    test_portfolio_docx_py --> app_schemas_research;
    test_portfolio_docx_py --> app_services_portfolio_docx;
    test_portfolio_docx_py --> app_schemas_research;
    test_portfolio_intelligence_py --> asyncio;
    test_portfolio_intelligence_py --> uuid;
    test_portfolio_intelligence_py --> pytest;
    test_portfolio_intelligence_py --> PIL;
    test_portfolio_intelligence_py --> app_core_database;
    test_portfolio_intelligence_py --> app_schemas_enums;
    test_portfolio_intelligence_py --> app_agents_conflict_resolution;
    test_portfolio_intelligence_py --> app_agents_reader;
    test_portfolio_intelligence_py --> app_agents_report_agent;
    test_portfolio_intelligence_py --> app_agents_validation;
    test_portfolio_intelligence_py --> app_schemas_research;
    test_portfolio_intelligence_py --> app_services_image_intelligence;
    test_portfolio_intelligence_py --> app_services_portfolio_intelligence;
    test_portfolio_intelligence_py --> app_services_product_registry;
    test_query_router_py --> app_agents_query_router;
    test_query_router_py --> app_schemas_enums;
    test_testing_docx_py --> asyncio;
    test_testing_docx_py --> docx;
    test_testing_docx_py --> app_core_config;
    test_testing_docx_py --> app_schemas_research;
    test_testing_docx_py --> app_services_testing_docx;
    test_universal_recovery_report_py --> json;
    test_universal_recovery_report_py --> logging;
    test_universal_recovery_report_py --> datetime;
    test_universal_recovery_report_py --> pathlib;
    test_universal_recovery_report_py --> pytest;
    test_universal_recovery_report_py --> app_agents_query_router;
    test_universal_recovery_report_py --> app_agents_research_agent;
    test_universal_recovery_report_py --> app_schemas_research;
    test_universal_recovery_report_py --> httpx;
    test_universal_recovery_report_py --> re;
    test_universal_recovery_report_py --> app_core_config;
    test_v04_upgrade_py --> pytest;
    test_v04_upgrade_py --> app_services_portfolio_intelligence;
    test_v04_upgrade_py --> app_services_vehicle_classifier;
    test_v04_upgrade_py --> app_schemas_research;
    crawler_py --> requests;
    crawler_py --> bs4;
    crawler_py --> kg_manager;
    crawler_py --> config;
    crawler_py --> time;
    diag_bharatbenz_py --> asyncio;
    diag_bharatbenz_py --> sys;
    diag_bharatbenz_py --> traceback;
    diag_bharatbenz_py --> os;
    diag_bharatbenz_py --> app_core_config;
    diag_bharatbenz_py --> app_services_oem_router;
    diag_bharatbenz_py --> app_services_agents_dynamic_research_agent;
    diag_bharatbenz_py --> app_services_portfolio_intelligence;
    kg_manager_py --> json;
    kg_manager_py --> sqlite3;
    kg_manager_py --> hashlib;
    kg_manager_py --> neo4j;
    kg_manager_py --> config;
    main_py --> schedule;
    main_py --> time;
    main_py --> kg_manager;
    main_py --> crawler;
    main_py --> config;
    auto_test_py --> sys;
    auto_test_py --> os;
    auto_test_py --> chatbot;
    auto_test_py --> time;
    chatbot_py --> os;
    chatbot_py --> sys;
    chatbot_py --> json;
    chatbot_py --> re;
    chatbot_py --> time;
    chatbot_py --> traceback;
    chatbot_py --> pathlib;
    chatbot_py --> typing;
    chatbot_py --> datetime;
    chatbot_py --> google;
    chatbot_py --> google_genai;
    chatbot_py --> tavily;
    chatbot_py --> groq;
    chatbot_py --> importlib_util;
    chatbot_py --> subprocess;
    comparative_engine_py --> os;
    comparative_engine_py --> json;
    comparative_engine_py --> re;
    comparative_engine_py --> logging;
    comparative_engine_py --> requests;
    config_py --> importlib_util;
    config_py --> os;
    config_py --> re;
    config_py --> logging;
    config_py --> threading;
    config_py --> time;
    config_py --> typing;
    config_py --> dataclasses;
    config_py --> subprocess;
    config_py --> sys;
    config_py --> pyspark_sql;
    dynamic_test_runner_py --> unittest;
    dynamic_test_runner_py --> os;
    dynamic_test_runner_py --> json;
    graph_service_py --> asyncio;
    graph_service_py --> logging;
    graph_service_py --> time;
    graph_service_py --> collections;
    graph_service_py --> collections_abc;
    graph_service_py --> dataclasses;
    graph_service_py --> typing;
    graph_service_py --> app_core_config;
    graph_service_py --> neo4j;
    graph_service_py --> neo4j_exceptions;
    graph_sync_py --> hashlib;
    graph_sync_py --> json;
    graph_sync_py --> datetime;
    graph_sync_py --> pathlib;
    graph_sync_py --> typing;
    graph_sync_py --> app_core_config;
    graph_sync_py --> app_services_graph_ingestion;
    knowledge_base_py --> re;
    knowledge_base_py --> typing;
    knowledge_base_py --> config;
    llm_formatter_py --> os;
    llm_formatter_py --> re;
    llm_formatter_py --> json;
    llm_formatter_py --> datetime;
    llm_formatter_py --> zoneinfo;
    llm_formatter_py --> openai;
    llm_formatter_py --> config;
    llm_formatter_py --> dbruntime_databricks_repl_context;
    main_py --> os;
    main_py --> sys;
    main_py --> chatbot;
    product_portfolio_agent_py --> sys;
    product_portfolio_agent_py --> os;
    product_portfolio_agent_py --> re;
    product_portfolio_agent_py --> json;
    product_portfolio_agent_py --> typing;
    product_portfolio_agent_py --> config;
    product_portfolio_agent_py --> knowledge_base;
    product_portfolio_agent_py --> search_pipeline;
    product_portfolio_agent_py --> llm_formatter;
    product_portfolio_agent_py --> sentiment_service;
    product_portfolio_agent_py --> comparative_engine;
    product_portfolio_agent_py --> recommendation_engine;
    product_portfolio_agent_py --> validation;
    product_portfolio_agent_py --> verification;
    recommendation_engine_py --> os;
    recommendation_engine_py --> json;
    recommendation_engine_py --> re;
    recommendation_engine_py --> logging;
    recommendation_engine_py --> requests;
    search_pipeline_py --> time;
    search_pipeline_py --> threading;
    search_pipeline_py --> urllib_parse;
    search_pipeline_py --> concurrent_futures;
    search_pipeline_py --> tavily;
    search_pipeline_py --> config;
    search_pipeline_py --> duckduckgo_search;
    sentiment_service_py --> os;
    sentiment_service_py --> json;
    sentiment_service_py --> re;
    sentiment_service_py --> logging;
    sentiment_service_py --> requests;
    validation_py --> re;
    validation_py --> urllib_parse;
    validation_py --> app_agents_product_validation;
    validation_py --> app_schemas_enums;
    validation_py --> app_schemas_research;
    validation_py --> app_services_oem_registry;
    validation_py --> app_services_zero_placeholder_policy;
    verification_py --> Levenshtein;
    test_queries_py --> os;
    test_queries_py --> app_orchestrator;
    test_queries_py --> app_logger;
    formatter_agent_py --> os;
    formatter_agent_py --> json;
    formatter_agent_py --> app_logger;
    formatter_agent_py --> services_llm_manager;
    kg_agent_py --> app_logger;
    portfolio_agent_py --> app_logger;
    query_planner_py --> app_logger;
    research_agent_py --> app_logger;
    retrieval_agent_py --> app_logger;
    validation_agent_py --> app_logger;
    api_py --> fastapi;
    api_py --> pydantic;
    api_py --> app_logger;
    api_py --> app_orchestrator;
    logger_py --> sys;
    logger_py --> os;
    logger_py --> logging;
    main_py --> sys;
    main_py --> os;
    main_py --> pathlib;
    main_py --> uvicorn;
    main_py --> app_logger;
    main_py --> app_api;
    main_py --> app_orchestrator;
    orchestrator_py --> app_logger;
    orchestrator_py --> pipelines_rag_pipeline;
    rag_pipeline_py --> app_logger;
    rag_pipeline_py --> services_intent_classifier;
    rag_pipeline_py --> services_entity_extractor;
    rag_pipeline_py --> services_query_router;
    rag_pipeline_py --> services_json_kg_service;
    rag_pipeline_py --> services_sqlite_service;
    rag_pipeline_py --> services_neo4j_service;
    rag_pipeline_py --> services_vector_service;
    rag_pipeline_py --> services_crawler_service;
    rag_pipeline_py --> agents_validation_agent;
    rag_pipeline_py --> agents_portfolio_agent;
    rag_pipeline_py --> agents_formatter_agent;
    retrieval_pipeline_py --> app_logger;
    retrieval_pipeline_py --> agents_research_agent;
    retrieval_pipeline_py --> agents_kg_agent;
    retrieval_pipeline_py --> agents_retrieval_agent;
    retrieval_pipeline_py --> services_crawler_service;
    retrieval_pipeline_py --> services_scraper_service;
    retrieval_pipeline_py --> services_json_kg_service;
    retrieval_pipeline_py --> services_neo4j_service;
    retrieval_pipeline_py --> services_vector_service;
    retrieval_pipeline_py --> services_sqlite_service;
    answer_planner_py --> typing;
    context_deduplicator_py --> typing;
    context_deduplicator_py --> hashlib;
    context_ranker_py --> json;
    context_ranker_py --> typing;
    crawler_service_py --> app_logger;
    crawler_service_py --> time;
    crawler_service_py --> os;
    crawler_service_py --> requests;
    entity_extractor_py --> json;
    entity_extractor_py --> os;
    entity_extractor_py --> re;
    fact_validator_py --> typing;
    intent_classifier_py --> re;
    json_kg_service_py --> json;
    json_kg_service_py --> os;
    json_kg_service_py --> app_logger;
    llm_manager_py --> os;
    llm_manager_py --> app_logger;
    llm_manager_py --> groq;
    llm_manager_py --> google;
    neo4j_service_py --> os;
    neo4j_service_py --> json;
    neo4j_service_py --> time;
    neo4j_service_py --> neo4j;
    neo4j_service_py --> app_logger;
    query_router_py --> services_json_kg_service;
    query_router_py --> services_sqlite_service;
    query_router_py --> services_neo4j_service;
    query_router_py --> services_vector_service;
    query_router_py --> services_comparison_engine;
    query_router_py --> app_logger;
    reasoning_engine_py --> typing;
    recommendation_engine_v2_py --> typing;
    response_generator_py --> typing;
    scraper_service_py --> app_logger;
    self_checker_py --> typing;
    sqlite_service_py --> sqlite3;
    sqlite_service_py --> app_logger;
    vector_service_py --> app_logger;
    test_answer_quality_py --> pytest;
    test_answer_quality_py --> services_response_generator;
    test_answer_quality_py --> services_self_checker;
    test_comparison_quality_py --> pytest;
    test_comparison_quality_py --> services_reasoning_engine;
    test_comparison_queries_py --> pytest;
    test_comparison_queries_py --> unittest_mock;
    test_comparison_queries_py --> pipelines_rag_pipeline;
    test_entity_extraction_py --> pytest;
    test_entity_extraction_py --> services_entity_extractor;
    test_full_mode_py --> os;
    test_full_mode_py --> pytest;
    test_full_mode_py --> app_orchestrator;
    test_intent_classifier_py --> pytest;
    test_intent_classifier_py --> services_intent_classifier;
    test_json_kg_py --> pytest;
    test_json_kg_py --> services_json_kg_service;
    test_json_kg_py --> json;
    test_json_only_py --> os;
    test_json_only_py --> pytest;
    test_json_only_py --> app_orchestrator;
    test_neo4j_connection_py --> pytest;
    test_neo4j_connection_py --> os;
    test_neo4j_connection_py --> json;
    test_neo4j_connection_py --> services_neo4j_service;
    test_neo4j_connection_py --> unittest_mock;
    test_neo4j_connection_py --> neo4j_exceptions;
    test_neo4j_mode_py --> os;
    test_neo4j_mode_py --> pytest;
    test_neo4j_mode_py --> app_orchestrator;
    test_product_queries_py --> pytest;
    test_product_queries_py --> unittest_mock;
    test_product_queries_py --> pipelines_rag_pipeline;
    test_reasoning_py --> pytest;
    test_reasoning_py --> services_reasoning_engine;
    test_recommendations_py --> pytest;
    test_recommendations_py --> services_recommendation_engine_v2;
    test_sqlite_mode_py --> os;
    test_sqlite_mode_py --> pytest;
    test_sqlite_mode_py --> app_orchestrator;
    scaffold_chatbot_py --> os;
    scaffold_chatbot_py --> shutil;
    scaffold_chatbot_py --> json;
    config_py --> os;
    build_obsidian_index_py --> os;
    build_obsidian_index_py --> re;
    build_obsidian_index_py --> ast;
```

## All Files
- [[README.md]]
- [[TODO.md]]
- [[audit_runner]]
- [[AUDIT_SUITE_README.md]]
- [[BharatBenz_Portfolio.md]]
- [[gen_portfolios]]
- [[TataMotors_Portfolio.md]]
- [[README.md]]
- [[env]]
- [[0001_initial]]
- [[0002_add_normalized_category_fields]]
- [[api]]
- [[main]]
- [[__init__]]
- [[competitive_analysis]]
- [[conflict_resolution]]
- [[crawler_agent]]
- [[decision]]
- [[discovery]]
- [[extraction]]
- [[gvw_recovery]]
- [[image_agents]]
- [[oem_discovery_agent]]
- [[planner]]
- [[portfolio_v2_agent]]
- [[procurement_analysis]]
- [[product_validation]]
- [[query_router]]
- [[reader]]
- [[recovery]]
- [[report_agent]]
- [[research_agent]]
- [[response_style]]
- [[upcoming_model]]
- [[validation]]
- [[__init__]]
- [[routes]]
- [[__init__]]
- [[chatbot_manager]]
- [[config]]
- [[database]]
- [[__init__]]
- [[complete_portfolio_report.md]]
- [[EXECUTIVE_SUMMARY.md]]
- [[PORTFOLIO_TRANSFORMATION_EXAMPLES.md]]
- [[QUICK_REFERENCE.md]]
- [[tata_portfolio_final.md]]
- [[vehicle_specification_sources.md]]
- [[ZERO_PLACEHOLDER_IMPLEMENTATION_COMPLETE.md]]
- [[ZERO_PLACEHOLDER_POLICY.md]]
- [[crawler]]
- [[source_adapters]]
- [[source_loader]]
- [[__init__]]
- [[framework]]
- [[pipeline_runner]]
- [[scheduler]]
- [[__init__]]
- [[knowledge]]
- [[__init__]]
- [[graph_scheduler]]
- [[ingest_pipeline]]
- [[relationship_updater]]
- [[sync_pipeline]]
- [[__init__]]
- [[context_builder]]
- [[entity_extractor]]
- [[graph_query_engine]]
- [[graph_rag]]
- [[__init__]]
- [[knowledge_repository]]
- [[__init__]]
- [[hybrid_retrieval]]
- [[__init__]]
- [[enums]]
- [[extracted_product]]
- [[research]]
- [[__init__]]
- [[catalog]]
- [[comparative_intelligence]]
- [[graph_ingestion]]
- [[graph_repository]]
- [[graph_retriever]]
- [[graph_service]]
- [[graph_sync]]
- [[image_intelligence]]
- [[knowledge_graph]]
- [[live_research]]
- [[oem_coverage]]
- [[oem_registry]]
- [[oem_router]]
- [[placeholder_number_extractor]]
- [[portfolio_analysis]]
- [[portfolio_docx]]
- [[portfolio_intelligence]]
- [[product_registry]]
- [[range_formatter]]
- [[registry_evidence]]
- [[source_cache]]
- [[storage_service]]
- [[synchronization]]
- [[sync_service]]
- [[testing_docx]]
- [[vehicle_classifier]]
- [[zero_placeholder_policy]]
- [[__init__]]
- [[dynamic_research_agent]]
- [[tata_specialized_agent]]
- [[__init__]]
- [[enhanced_pipeline]]
- [[pipeline]]
- [[application_agent]]
- [[base]]
- [[gvw_agent]]
- [[passenger_agent]]
- [[payload_agent]]
- [[price_agent]]
- [[range_agent]]
- [[upcoming_agent]]
- [[validity_tester]]
- [[__init__]]
- [[scraper_utils]]
- [[validity_tester]]
- [[__init__]]
- [[vector_service]]
- [[__init__]]
- [[docx_verification_output.md]]
- [[universal_recovery_audit_report.md]]
- [[DEMO.md]]
- [[README.md]]
- [[test_queries]]
- [[README.md]]
- [[deep_research_agent]]
- [[formatter_agent]]
- [[kg_agent]]
- [[portfolio_agent]]
- [[query_planner]]
- [[research_agent]]
- [[retrieval_agent]]
- [[validation_agent]]
- [[__init__]]
- [[api]]
- [[logger]]
- [[main]]
- [[orchestrator]]
- [[__init__]]
- [[rag_pipeline]]
- [[retrieval_pipeline]]
- [[__init__]]
- [[populate_kb]]
- [[scaffold_chatbot]]
- [[answer_planner]]
- [[comparison_engine]]
- [[context_deduplicator]]
- [[context_ranker]]
- [[crawler_service]]
- [[entity_extractor]]
- [[fact_validator]]
- [[intent_classifier]]
- [[json_kg_service]]
- [[llm_manager]]
- [[neo4j_service]]
- [[query_router]]
- [[reasoning_engine]]
- [[recommendation_engine_v2]]
- [[response_generator]]
- [[scraper_service]]
- [[self_checker]]
- [[sqlite_service]]
- [[vector_service]]
- [[__init__]]
- [[config]]
- [[crawler]]
- [[kg_manager]]
- [[main]]
- [[draf_ingestion_pipeline]]
- [[image_validator]]
- [[oem_test_suite]]
- [[test_api]]
- [[test_discovery]]
- [[test_docx_portfolio_completeness]]
- [[test_dynamic_discovery]]
- [[test_evidence_reporting]]
- [[test_platform_architecture]]
- [[test_portfolio_docx]]
- [[test_portfolio_intelligence]]
- [[test_query_router]]
- [[test_testing_docx]]
- [[test_universal_recovery_report]]
- [[test_v04_upgrade]]
- [[README.md]]
- [[crawler]]
- [[diag_bharatbenz]]
- [[kg_manager]]
- [[main]]
- [[README.md]]
- [[PROJECT_HANDOVER_MASTER.md]]
- [[QUERY_FLOW.md]]
- [[TODO.md]]
- [[auto_test]]
- [[chatbot]]
- [[comparative_engine]]
- [[config]]
- [[DEMO.md]]
- [[dynamic_test_runner]]
- [[graph_service]]
- [[graph_sync]]
- [[knowledge_base]]
- [[llm_formatter]]
- [[main]]
- [[product_portfolio_agent]]
- [[README.md]]
- [[recommendation_engine]]
- [[search_pipeline]]
- [[sentiment_service]]
- [[validation]]
- [[verification]]
- [[__init__]]
- [[compatibility_report.md]]
- [[DEMO.md]]
- [[json_only_evaluation.md]]
- [[README.md]]
- [[test_queries]]
- [[README.md]]
- [[formatter_agent]]
- [[kg_agent]]
- [[portfolio_agent]]
- [[query_planner]]
- [[research_agent]]
- [[retrieval_agent]]
- [[validation_agent]]
- [[__init__]]
- [[api]]
- [[logger]]
- [[main]]
- [[orchestrator]]
- [[__init__]]
- [[architecture.md]]
- [[database_modes.md]]
- [[data_flow.md]]
- [[rag_pipeline]]
- [[retrieval_pipeline]]
- [[__init__]]
- [[answer_planner]]
- [[comparison_engine]]
- [[context_deduplicator]]
- [[context_ranker]]
- [[crawler_service]]
- [[entity_extractor]]
- [[fact_validator]]
- [[intent_classifier]]
- [[json_kg_service]]
- [[llm_manager]]
- [[neo4j_service]]
- [[query_router]]
- [[reasoning_engine]]
- [[recommendation_engine_v2]]
- [[response_generator]]
- [[scraper_service]]
- [[self_checker]]
- [[sqlite_service]]
- [[vector_service]]
- [[__init__]]
- [[test_answer_quality]]
- [[test_comparison_quality]]
- [[test_comparison_queries]]
- [[test_entity_extraction]]
- [[test_full_mode]]
- [[test_intent_classifier]]
- [[test_json_kg]]
- [[test_json_only]]
- [[test_neo4j_connection]]
- [[test_neo4j_mode]]
- [[test_product_queries]]
- [[test_reasoning]]
- [[test_recommendations]]
- [[test_sqlite_mode]]
- [[__init__]]
- [[scaffold_chatbot]]
- [[config]]
- [[agent.md]]
- [[AgenticWorkflow.md]]
- [[AGENT_SPECIFICATIONS.md]]
- [[API_Documentation.md]]
- [[API_REFERENCE.md]]
- [[ARCHITECTURE.md]]
- [[ARCHITECTURE_DIAGRAMS.md]]
- [[DATABASE_SCHEMA.md]]
- [[DEPLOYMENT.md]]
- [[DEPLOYMENT_ALTERNATIVES.md]]
- [[ENVIRONMENT.md]]
- [[FOLDER_STRUCTURE.md]]
- [[frontend-integration-report.md]]
- [[GraphRAG.md]]
- [[HANDOVER_GUIDE.md]]
- [[INDEX.md]]
- [[INFORMATICS.md]]
- [[Neo4j_Guide.md]]
- [[PORTFOLIO_AGENT.md]]
- [[PROJECT_AUDIT.md]]
- [[PROJECT_DOCUMENTATION.md]]
- [[R24.md]]
- [[README.md]]
- [[REFACTOR_SUMMARY.md]]
- [[Research 19 Jan.md]]
- [[RESEARCH.md]]
- [[RETRIEVAL_FLOW.md]]
- [[RUN_DEMO_SCRIPT.md]]
- [[SECURITY.md]]
- [[Testing.md]]
- [[TEST_REPORT.md]]
- [[INDEX.md]]
- [[README.md]]
- [[CodingStandards.md]]
- [[Context.md]]
- [[CurrentStatus.md]]
- [[DependencyMap.md]]
- [[FeatureRegistry.md]]
- [[FolderMap.md]]
- [[ImportantFiles.md]]
- [[Rules.md]]
- [[SystemArchitecture.md]]
- [[Overview.md]]
- [[build_obsidian_index]]
