# Opent - Hyperlocal Marketplace Platform

A comprehensive SaaS platform connecting local vendors with nearby customers. Built with React + TypeScript frontend and Python FastAPI backend.

## 🚀 Features

### For Customers
- 📍 Geo-location based vendor discovery
- 🔍 Product search with filters and price comparison
- 🛒 Multi-vendor shopping cart
- 💳 Multiple payment options (UPI, Cards, Wallets, COD)
- 📦 Real-time order tracking
- ⭐ Rating and review system

### For Vendors
- 🏪 Shop profile management
- 📦 Product catalog with inventory management
- 📋 Order management with status updates
- 👥 Delivery staff management
- 📊 Sales analytics and reporting
- ✅ KYC verification workflow

### For Delivery Partners
- 📱 Mobile-optimized delivery app
- 🗺️ GPS navigation and route optimization
- 📍 Real-time location tracking
- ✅ OTP-based delivery verification
- 💰 Earnings tracking

### For Admins
- 📊 Dashboard with platform analytics
- ✅ Vendor approval and KYC management
- 📋 Order and dispute management
- 📈 Financial reports
- 🔒 Audit logging

## 🏗️ Architecture

### Tech Stack

**Frontend:**
- React 18 with TypeScript
- Vite for build tooling
- Tailwind CSS for styling
- Zustand for state management
- React Query for server state
- React Router for navigation
- Recharts for analytics
- Leaflet for maps

**Backend:**
- Python 3.12 with FastAPI
- SQLAlchemy 2.0 ORM
- PostgreSQL + PostGIS (production)
- SQLite (development)
- Redis for caching
- Celery for background tasks
- WebSockets for real-time updates

**Infrastructure:**
- Docker & Docker Compose
- GitHub Actions for CI/CD
- Nginx reverse proxy
- MinIO/S3 for file storage

## 📁 Project Structure

```
opent-marketplace/
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── api/v1/         # API routes
│   │   ├── core/           # Config, security, logging
│   │   ├── db/             # Database setup
│   │   ├── models/         # SQLAlchemy models
│   │   ├── schemas/        # Pydantic schemas
│   │   ├── services/       # Business logic
│   │   └── utils/          # Utilities
│   ├── alembic/            # Database migrations
│   └── tests/              # Test suite
├── frontend/               # React frontend
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── pages/          # Page components
│   │   ├── hooks/          # Custom hooks
│   │   ├── services/       # API services
│   │   ├── store/          # Zustand stores
│   │   └── types/          # TypeScript types
│   └── public/             # Static assets
└── docker-compose.yml      # Full stack deployment
```

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Node.js 18+ (for local frontend development)
- Python 3.12+ (for local backend development)

### Using Docker (Recommended)

```bash
# Clone the repository
git clone <repository-url>
cd opent-marketplace

# Start all services
docker-compose up -d

# Access the application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Local Development

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Setup database
alembic upgrade head

# Run development server
uvicorn app.main:app --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## 📚 API Documentation

The API follows RESTful principles with OpenAPI documentation available at `/docs` when running the backend.

### Authentication
- JWT-based authentication with refresh tokens
- Role-based access control (RBAC)
- Phone OTP and email/password login options

### Key Endpoints

| Endpoint | Description |
|----------|-------------|
| `POST /api/v1/auth/send-otp` | Send OTP for login |
| `POST /api/v1/auth/verify-otp` | Verify OTP and get tokens |
| `GET /api/v1/vendors/nearby` | Find nearby vendors |
| `GET /api/v1/products/search` | Search products |
| `POST /api/v1/orders` | Create order |
| `GET /api/v1/orders/{id}/track` | Track order status |

## 🔐 Environment Variables

### Backend (.env)
```env
DATABASE_URL=postgresql://user:pass@localhost/opent
REDIS_URL=redis://localhost:6379
SECRET_KEY=your-secret-key
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=7
RAZORPAY_KEY_ID=your-key
RAZORPAY_KEY_SECRET=your-secret
```

### Frontend (.env)
```env
VITE_API_URL=http://localhost:8000/api/v1
VITE_WS_URL=ws://localhost:8000/ws
VITE_MAPBOX_TOKEN=your-token
```

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test

# E2E tests
npm run test:e2e
```

## 📦 Deployment

### Production Deployment

1. **Build Docker images:**
```bash
docker-compose -f docker-compose.prod.yml build
docker-compose -f docker-compose.prod.yml up -d
```

2. **Run migrations:**
```bash
docker-compose exec backend alembic upgrade head
```

3. **Create admin user:**
```bash
docker-compose exec backend python -c "from app.scripts.create_admin import create_admin; create_admin()"
```

## 🛡️ Security

- JWT tokens with short expiry and refresh rotation
- Password hashing with bcrypt
- Rate limiting on all endpoints
- CORS protection
- SQL injection prevention via ORM
- XSS protection via React auto-escaping
- Input validation with Pydantic
- File upload validation and scanning
- Audit logging for all mutations

## 📈 Performance

- Database query optimization with indexes
- Redis caching for frequently accessed data
- CDN for static assets and images
- Lazy loading for frontend routes
- Image optimization and WebP conversion
- Connection pooling
- Async database operations

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- FastAPI team for the excellent web framework
- React team for the frontend library
- Tailwind CSS for the utility-first CSS framework
- All open-source contributors

## 📞 Support

For support, email support@opent.com or join our Slack channel.

---

Built with ❤️ by the Opent Team
