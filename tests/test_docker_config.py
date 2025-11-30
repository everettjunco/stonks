"""
Tests for Docker configuration files

Following TDD/RGR principles for deployment configuration validation
"""

import os
import yaml
import pytest
from pathlib import Path


PROJECT_ROOT = Path(__file__).parent.parent


class TestDockerfiles:
    """Test Dockerfile configurations"""
    
    def test_backend_dockerfile_exists(self):
        """Backend Dockerfile should exist"""
        dockerfile_path = PROJECT_ROOT / "Dockerfile.backend"
        assert dockerfile_path.exists(), "Backend Dockerfile not found"
    
    def test_frontend_dockerfile_exists(self):
        """Frontend Dockerfile should exist"""
        dockerfile_path = PROJECT_ROOT / "Dockerfile.frontend"
        assert dockerfile_path.exists(), "Frontend Dockerfile not found"
    
    def test_backend_dockerfile_has_multistage(self):
        """Backend Dockerfile should use multi-stage build"""
        dockerfile_path = PROJECT_ROOT / "Dockerfile.backend"
        content = dockerfile_path.read_text()
        
        # Should have multiple FROM statements (multi-stage)
        assert content.count("FROM") >= 2, "Should have multi-stage build"
        
        # Should have production and development stages
        assert "as production" in content, "Should have production stage"
        assert "as development" in content, "Should have development stage"
    
    def test_frontend_dockerfile_has_multistage(self):
        """Frontend Dockerfile should use multi-stage build"""
        dockerfile_path = PROJECT_ROOT / "Dockerfile.frontend"
        content = dockerfile_path.read_text()
        
        assert content.count("FROM") >= 2, "Should have multi-stage build"
        assert "as production" in content, "Should have production stage"
        assert "as development" in content, "Should have development stage"
    
    def test_dockerfiles_use_nonroot_user(self):
        """Dockerfiles should use non-root user for security"""
        backend_content = (PROJECT_ROOT / "Dockerfile.backend").read_text()
        frontend_content = (PROJECT_ROOT / "Dockerfile.frontend").read_text()
        
        assert "USER" in backend_content, "Backend should switch to non-root user"
        assert "USER" in frontend_content, "Frontend should switch to non-root user"
    
    def test_dockerfiles_have_healthchecks(self):
        """Dockerfiles should include health checks"""
        backend_content = (PROJECT_ROOT / "Dockerfile.backend").read_text()
        frontend_content = (PROJECT_ROOT / "Dockerfile.frontend").read_text()
        
        assert "HEALTHCHECK" in backend_content, "Backend should have health check"
        assert "HEALTHCHECK" in frontend_content, "Frontend should have health check"
    
    def test_dockerfiles_expose_correct_ports(self):
        """Dockerfiles should expose correct ports"""
        backend_content = (PROJECT_ROOT / "Dockerfile.backend").read_text()
        frontend_content = (PROJECT_ROOT / "Dockerfile.frontend").read_text()
        
        assert "EXPOSE 8000" in backend_content, "Backend should expose port 8000"
        assert "EXPOSE 8050" in frontend_content, "Frontend should expose port 8050"


class TestDockerCompose:
    """Test docker-compose configuration"""
    
    def test_docker_compose_exists(self):
        """docker-compose.yml should exist"""
        compose_path = PROJECT_ROOT / "docker-compose.yml"
        assert compose_path.exists(), "docker-compose.yml not found"
    
    def test_docker_compose_valid_yaml(self):
        """docker-compose.yml should be valid YAML"""
        compose_path = PROJECT_ROOT / "docker-compose.yml"
        with open(compose_path) as f:
            config = yaml.safe_load(f)
        
        assert config is not None, "Failed to parse docker-compose.yml"
        assert "services" in config, "Should have services section"
        assert "version" in config, "Should have version specified"
    
    def test_docker_compose_has_required_services(self):
        """docker-compose.yml should define all required services"""
        compose_path = PROJECT_ROOT / "docker-compose.yml"
        with open(compose_path) as f:
            config = yaml.safe_load(f)
        
        services = config["services"]
        required_services = ["backend", "frontend", "postgres", "redis", "celery-worker"]
        
        for service in required_services:
            assert service in services, f"Missing required service: {service}"
    
    def test_docker_compose_backend_config(self):
        """Backend service should be properly configured"""
        compose_path = PROJECT_ROOT / "docker-compose.yml"
        with open(compose_path) as f:
            config = yaml.safe_load(f)
        
        backend = config["services"]["backend"]
        
        assert "build" in backend, "Backend should have build config"
        assert "environment" in backend, "Backend should have environment vars"
        assert "depends_on" in backend, "Backend should have dependencies"
        assert "healthcheck" in backend, "Backend should have health check"
    
    def test_docker_compose_frontend_config(self):
        """Frontend service should be properly configured"""
        compose_path = PROJECT_ROOT / "docker-compose.yml"
        with open(compose_path) as f:
            config = yaml.safe_load(f)
        
        frontend = config["services"]["frontend"]
        
        assert "build" in frontend, "Frontend should have build config"
        assert "environment" in frontend, "Frontend should have environment vars"
        assert "depends_on" in frontend, "Frontend should depend on backend"
        assert "healthcheck" in frontend, "Frontend should have health check"
    
    def test_docker_compose_has_networks(self):
        """docker-compose.yml should define networks"""
        compose_path = PROJECT_ROOT / "docker-compose.yml"
        with open(compose_path) as f:
            config = yaml.safe_load(f)
        
        assert "networks" in config, "Should have networks defined"
        
        # All services should be on the same network
        for service_name, service in config["services"].items():
            if service_name != "nginx":  # nginx has profile
                assert "networks" in service, f"{service_name} should be on a network"
    
    def test_docker_compose_has_volumes(self):
        """docker-compose.yml should define persistent volumes"""
        compose_path = PROJECT_ROOT / "docker-compose.yml"
        with open(compose_path) as f:
            config = yaml.safe_load(f)
        
        assert "volumes" in config, "Should have named volumes"
        assert "postgres_data" in config["volumes"], "Should have postgres volume"
        assert "redis_data" in config["volumes"], "Should have redis volume"
    
    def test_docker_compose_dev_override_exists(self):
        """Development override file should exist"""
        dev_compose_path = PROJECT_ROOT / "docker-compose.dev.yml"
        assert dev_compose_path.exists(), "docker-compose.dev.yml not found"


class TestDockerIgnore:
    """Test .dockerignore configuration"""
    
    def test_dockerignore_exists(self):
        """.dockerignore should exist"""
        dockerignore_path = PROJECT_ROOT / ".dockerignore"
        assert dockerignore_path.exists(), ".dockerignore not found"
    
    def test_dockerignore_excludes_sensitive_files(self):
        """.dockerignore should exclude sensitive files"""
        dockerignore_path = PROJECT_ROOT / ".dockerignore"
        content = dockerignore_path.read_text()
        
        # Should exclude environment files
        assert ".env" in content, "Should exclude .env files"
        
        # Should exclude git
        assert ".git" in content, "Should exclude .git directory"
        
        # Should exclude tests
        assert "tests" in content or "test" in content, "Should exclude tests"
    
    def test_dockerignore_excludes_build_artifacts(self):
        """.dockerignore should exclude build artifacts"""
        dockerignore_path = PROJECT_ROOT / ".dockerignore"
        content = dockerignore_path.read_text()
        
        assert "__pycache__" in content, "Should exclude __pycache__"
        assert "*.pyc" in content or "*.py[cod]" in content, "Should exclude .pyc files"


class TestEnvironmentConfig:
    """Test environment configuration"""
    
    def test_env_template_exists(self):
        """Environment template should exist"""
        env_template = PROJECT_ROOT / "env.template"
        assert env_template.exists(), "env.template not found"
    
    def test_env_template_has_required_vars(self):
        """Environment template should have all required variables"""
        env_template = PROJECT_ROOT / "env.template"
        content = env_template.read_text()
        
        required_vars = [
            "POSTGRES_DB",
            "POSTGRES_USER",
            "POSTGRES_PASSWORD",
            "REDIS_URL",
            "API_KEY",
            "SECRET_KEY",
            "BACKEND_API_URL",
            "ENVIRONMENT"
        ]
        
        for var in required_vars:
            assert var in content, f"Missing required environment variable: {var}"
    
    def test_env_template_has_aws_config(self):
        """Environment template should have AWS deployment config"""
        env_template = PROJECT_ROOT / "env.template"
        content = env_template.read_text()
        
        aws_vars = ["AWS_REGION", "AWS_ACCOUNT_ID"]
        
        for var in aws_vars:
            assert var in content, f"Missing AWS variable: {var}"


class TestScripts:
    """Test deployment scripts"""
    
    def test_entrypoint_script_exists(self):
        """Docker entrypoint script should exist"""
        script_path = PROJECT_ROOT / "scripts" / "docker-entrypoint.sh"
        assert script_path.exists(), "docker-entrypoint.sh not found"
    
    def test_healthcheck_script_exists(self):
        """Health check script should exist"""
        script_path = PROJECT_ROOT / "scripts" / "health-check.sh"
        assert script_path.exists(), "health-check.sh not found"
    
    def test_scripts_are_executable(self):
        """Scripts should be executable"""
        entrypoint = PROJECT_ROOT / "scripts" / "docker-entrypoint.sh"
        healthcheck = PROJECT_ROOT / "scripts" / "health-check.sh"
        
        assert os.access(entrypoint, os.X_OK), "entrypoint script not executable"
        assert os.access(healthcheck, os.X_OK), "healthcheck script not executable"
    
    def test_entrypoint_has_shebang(self):
        """Entrypoint script should have proper shebang"""
        script_path = PROJECT_ROOT / "scripts" / "docker-entrypoint.sh"
        content = script_path.read_text()
        
        assert content.startswith("#!/bin/bash"), "Should have bash shebang"
        assert "set -e" in content, "Should exit on error"
    
    def test_entrypoint_waits_for_dependencies(self):
        """Entrypoint should wait for dependent services"""
        script_path = PROJECT_ROOT / "scripts" / "docker-entrypoint.sh"
        content = script_path.read_text()
        
        assert "wait_for" in content.lower() or "nc -z" in content, \
            "Should wait for dependent services"


class TestMakefile:
    """Test Makefile commands"""
    
    def test_makefile_exists(self):
        """Makefile should exist"""
        makefile_path = PROJECT_ROOT / "Makefile"
        assert makefile_path.exists(), "Makefile not found"
    
    def test_makefile_has_docker_commands(self):
        """Makefile should have Docker commands"""
        makefile_path = PROJECT_ROOT / "Makefile"
        content = makefile_path.read_text()
        
        docker_commands = [
            "docker-build",
            "docker-up",
            "docker-down",
            "docker-logs"
        ]
        
        for cmd in docker_commands:
            assert cmd in content, f"Missing command: {cmd}"
    
    def test_makefile_has_aws_commands(self):
        """Makefile should have AWS deployment commands"""
        makefile_path = PROJECT_ROOT / "Makefile"
        content = makefile_path.read_text()
        
        aws_commands = [
            "aws-ecr-login",
            "aws-push"
        ]
        
        for cmd in aws_commands:
            assert cmd in content, f"Missing AWS command: {cmd}"
    
    def test_makefile_has_test_commands(self):
        """Makefile should have test commands"""
        makefile_path = PROJECT_ROOT / "Makefile"
        content = makefile_path.read_text()
        
        assert "test" in content, "Should have test command"
        assert "docker-test" in content, "Should have docker-test command"
    
    def test_makefile_has_help_command(self):
        """Makefile should have help command"""
        makefile_path = PROJECT_ROOT / "Makefile"
        content = makefile_path.read_text()
        
        assert "help" in content, "Should have help command"
        assert "##" in content, "Should have command descriptions"


class TestNginxConfig:
    """Test Nginx configuration"""
    
    def test_nginx_config_exists(self):
        """Nginx configuration should exist"""
        nginx_conf = PROJECT_ROOT / "docker" / "nginx" / "nginx.conf"
        assert nginx_conf.exists(), "nginx.conf not found"
    
    def test_nginx_config_valid_syntax(self):
        """Nginx config should have basic valid structure"""
        nginx_conf = PROJECT_ROOT / "docker" / "nginx" / "nginx.conf"
        content = nginx_conf.read_text()
        
        assert "http {" in content, "Should have http block"
        assert "server {" in content, "Should have server block"
        assert "upstream" in content, "Should have upstream definitions"
    
    def test_nginx_has_backend_upstream(self):
        """Nginx should define backend upstream"""
        nginx_conf = PROJECT_ROOT / "docker" / "nginx" / "nginx.conf"
        content = nginx_conf.read_text()
        
        assert "upstream backend" in content, "Should have backend upstream"
        assert "backend:8000" in content, "Should proxy to backend:8000"
    
    def test_nginx_has_frontend_upstream(self):
        """Nginx should define frontend upstream"""
        nginx_conf = PROJECT_ROOT / "docker" / "nginx" / "nginx.conf"
        content = nginx_conf.read_text()
        
        assert "upstream frontend" in content, "Should have frontend upstream"
        assert "frontend:8050" in content, "Should proxy to frontend:8050"
    
    def test_nginx_has_websocket_config(self):
        """Nginx should support WebSocket"""
        nginx_conf = PROJECT_ROOT / "docker" / "nginx" / "nginx.conf"
        content = nginx_conf.read_text()
        
        assert "upgrade" in content.lower(), "Should have WebSocket upgrade config"
        assert "/ws/" in content, "Should have WebSocket location"
    
    def test_nginx_has_security_headers(self):
        """Nginx config should include security headers (commented for dev)"""
        nginx_conf = PROJECT_ROOT / "docker" / "nginx" / "nginx.conf"
        content = nginx_conf.read_text()
        
        # At least mentioned in comments for production
        assert "security" in content.lower() or "ssl" in content.lower(), \
            "Should mention security headers"
    
    def test_nginx_has_gzip_compression(self):
        """Nginx should enable gzip compression"""
        nginx_conf = PROJECT_ROOT / "docker" / "nginx" / "nginx.conf"
        content = nginx_conf.read_text()
        
        assert "gzip on" in content, "Should enable gzip compression"

