# Opent Marketplace Frontend

A modern, responsive React + TypeScript frontend for the Opent hyperlocal marketplace application.

## Features

- ⚡ **Vite** - Fast development and optimized builds
- 🔷 **TypeScript** - Type-safe development
- 🎨 **Tailwind CSS** - Utility-first styling
- 🔄 **React Query** - Server state management
- 🗂️ **Zustand** - Client state management
- 📝 **React Hook Form + Zod** - Form handling and validation
- 🧭 **React Router** - Client-side routing
- 🔔 **React Hot Toast** - Notifications
- 🎭 **Headless UI** - Accessible UI components

## Project Structure

```
src/
├── components/          # Reusable UI components
│   ├── common/         # Shared components (Button, Input, etc.)
│   ├── layout/         # Layout components (Header, Footer, etc.)
│   └── vendor/         # Vendor-specific components
├── pages/              # Page components
│   ├── auth/           # Authentication pages
│   ├── home/           # Home page
│   ├── vendor/         # Vendor pages
│   ├── product/        # Product pages
│   ├── cart/           # Cart and checkout
│   └── user/           # User profile pages
├── hooks/              # Custom React hooks
├── services/           # API services
├── store/              # Zustand stores
├── types/              # TypeScript interfaces
├── utils/              # Utility functions
├── styles/             # Global styles
└── assets/             # Images, fonts, etc.
```

## Getting Started

### Prerequisites

- Node.js 18+ 
- npm 9+

### Installation

1. Install dependencies:
```bash
npm install
```

2. Copy environment variables:
```bash
cp .env.example .env
```

3. Update `.env` with your configuration

4. Start development server:
```bash
npm run dev
```

The application will be available at `http://localhost:3000`

### Build for Production

```bash
npm run build
```

### Docker

Build and run with Docker:

```bash
docker build -t opent-frontend .
docker run -p 80:80 opent-frontend
```

## Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build
- `npm run lint` - Run ESLint
- `npm run lint:fix` - Fix ESLint issues
- `npm run format` - Format code with Prettier
- `npm run type-check` - Run TypeScript type checking

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `VITE_API_URL` | Backend API URL | `http://localhost:8000/api/v1` |
| `VITE_APP_NAME` | Application name | `Opent` |
| `VITE_ENABLE_ANALYTICS` | Enable analytics | `false` |
| `VITE_CURRENCY` | Default currency | `USD` |

## Contributing

1. Create a feature branch
2. Make your changes
3. Run linting and type checking
4. Submit a pull request

## License

MIT
