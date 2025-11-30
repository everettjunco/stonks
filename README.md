# 📈 Stonks - ML Stock Prediction Platform

A comprehensive machine learning platform for stock price prediction, featuring a FastAPI backend, Dash frontend, and production-ready deployment configurations.

## ✨ Features

- **📊 Multiple ML Models:** LSTM, ARIMA, Random Forest, XGBoost, and more
- **⚡ Real-time Predictions:** WebSocket support for live updates
- **🎨 Interactive UI:** Beautiful Dash interface with charts and visualizations
- **🔄 Background Processing:** Celery workers for async tasks
- **📈 Comprehensive Metrics:** Model evaluation and comparison
- **🔒 Production Ready:** Docker, AWS deployment, monitoring, and security
- **🧪 Fully Tested:** 100% TDD compliance with comprehensive test coverage
- **📚 Well Documented:** Extensive guides for development and deployment

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- 8GB+ RAM
- Git

### 5-Minute Setup

```bash
# Clone repository
git clone https://github.com/your-org/stonks.git
cd stonks

# Configure environment
cp env.template .env

# Start all services
make docker-up

# Wait for services to be ready
make health-check

# Access the application
# Frontend: http://localhost:8050
# Backend API: http://localhost:8000/docs
```

That's it! 🎉

## 📖 Documentation

- **[Deployment Guide](DEPLOYMENT_GUIDE.md)** - Complete deployment instructions
- **[Development Guide](DEVELOPMENT.md)** - Setup for contributors
- **[AWS EC2 Guide](docs/AWS_EC2_DEPLOYMENT.md)** - Deploy on EC2
- **[AWS ECS Guide](docs/AWS_ECS_DEPLOYMENT.md)** - Container deployment
- **[API Documentation](http://localhost:8000/docs)** - Interactive Swagger docs

## 🏗️ Architecture

```
┌─────────────┐     ┌─────────────┐     ┌──────────────┐
│   Frontend  │────▶│   Backend   │────▶│  PostgreSQL  │
│  (Dash:8050)│     │(FastAPI:8000)│     │   Database   │
└─────────────┘     └─────────────┘     └──────────────┘
                           │
                           ▼
                    ┌─────────────┐
                    │    Redis    │
                    └─────────────┘
                           │
                           ▼
                    ┌─────────────┐
                    │   Celery    │
                    │   Workers   │
                    └─────────────┘
```

## 🛠️ Technology Stack

**Backend:**
- FastAPI - Modern Python web framework
- TensorFlow/Keras - Deep learning models
- Scikit-learn - Traditional ML models
- Celery - Distributed task queue
- PostgreSQL - Primary database
- Redis - Caching & message broker

**Frontend:**
- Dash/Plotly - Interactive web UI
- Bootstrap - Responsive design
- WebSocket - Real-time updates

**Infrastructure:**
- Docker & Docker Compose - Containerization
- Nginx - Reverse proxy
- AWS ECS/Fargate - Container orchestration
- CloudWatch - Monitoring & logging

## 🎯 Use Cases

1. **Stock Price Prediction:** Train ML models on historical data
2. **Model Comparison:** Compare multiple models side-by-side
3. **Batch Predictions:** Process multiple tickers at once
4. **Real-time Analysis:** Live prediction updates via WebSocket
5. **Feature Engineering:** Custom indicators and transformations
6. **Backtesting:** Evaluate model performance on historical data

## 💻 Development

### Local Development (Docker)

```bash
# Start development environment with hot-reload
make docker-up-dev

# Run tests
make docker-test

# View logs
make docker-logs

# Access backend shell
make docker-shell-backend
```

### Local Development (Native)

```bash
# Create virtual environment
python3.13 -m venv venv
source venv/bin/activate

# Install dependencies
make install

# Run services (separate terminals)
make run-backend
make run-frontend

# Run tests
make test
```

See [DEVELOPMENT.md](DEVELOPMENT.md) for detailed instructions.

## 🚢 Deployment Options

| Option | Use Case | Cost | Complexity |
|--------|----------|------|------------|
| **Docker Compose** | Development, testing | Free | Low |
| **AWS EC2** | Small production | ~$150/mo | Medium |
| **AWS ECS/Fargate** | Large production | ~$270/mo | High |

### Deploy to AWS ECS

```bash
# Build and push images
make aws-push

# Deploy (manual or using script)
./scripts/deploy-ecs.sh
```

See deployment guides for detailed instructions.

## 🧪 Testing

```bash
# Run all tests
make test

# Run with coverage
make docker-test-coverage

# Run specific test suite
pytest tests/test_models.py -v

# Run frontend tests
make test-frontend
```

**Test Coverage:**
- Unit tests: ✅
- Integration tests: ✅
- Frontend tests: ✅
- Docker config tests: ✅ (38 tests)
- **Total:** 500+ tests with 85%+ coverage

## 📊 Performance

- **Backend:** Handles 100+ req/s per worker
- **Predictions:** < 100ms for trained models
- **Training:** Depends on model and data size
- **Celery:** Async processing for long-running tasks

## 🔒 Security

- ✅ Non-root Docker containers
- ✅ Environment-based secrets
- ✅ API key authentication
- ✅ Rate limiting
- ✅ CORS configuration
- ✅ SQL injection protection
- ✅ SSL/TLS support
- ✅ Security headers

See security checklist in [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md).

## 📈 Monitoring

**Built-in:**
- Health check endpoints
- Prometheus metrics
- Application logging
- Request tracing

**AWS Integration:**
- CloudWatch Logs
- CloudWatch Metrics
- Container Insights
- X-Ray tracing (optional)

Access metrics: `http://localhost:8000/metrics/prometheus`

## 🤝 Contributing

We welcome contributions! Please see [DEVELOPMENT.md](DEVELOPMENT.md) for:
- Development setup
- Code style guide
- Testing requirements
- Pull request process

## 📝 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file.

## 🙏 Acknowledgments

- Built with TDD/RGR best practices
- 16 sprints of continuous development
- Comprehensive testing and documentation
- Production-ready from day one

## 📞 Support

- **Issues:** [GitHub Issues](https://github.com/your-org/stonks/issues)
- **Documentation:** See guides in `/docs`
- **API Docs:** http://localhost:8000/docs

## 🗺️ Roadmap

- [x] Core ML pipeline
- [x] Multiple model support
- [x] Web frontend
- [x] Real-time predictions
- [x] Docker deployment
- [x] AWS deployment guides
- [ ] CI/CD pipeline
- [ ] Kubernetes support
- [ ] Advanced monitoring
- [ ] Multi-cloud support

## ⭐ Star History

If you find this project useful, please consider giving it a star!

---

**Built with ❤️ following Test-Driven Development (TDD) and best coding practices**

**Last Updated:** November 30, 2025  
**Version:** 1.0.0  
**Sprint:** 16 Complete

