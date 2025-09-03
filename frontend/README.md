# Wufeng Lin Family Search - Next.js Frontend

A modern React-based frontend for multilingual semantic search across Chinese, English, and Japanese historical texts.

## Features

- 🌐 **Multilingual Search**: Search across Chinese, English, and Japanese collections
- 🎨 **Modern UI**: Beautiful, responsive design with Tailwind CSS
- ⚡ **Real-time Search**: Instant results with loading states
- 🏷️ **Language Filtering**: Filter results by specific languages
- 📊 **Similarity Scores**: View semantic similarity rankings
- 📱 **Mobile Responsive**: Works on all devices

## Quick Start

1. **Install dependencies**:
   ```bash
   cd frontend
   npm install
   ```

2. **Start development server**:
   ```bash
   npm run dev
   ```

3. **Access the application**:
   - Frontend: http://localhost:3000
   - API: http://localhost:8080 (FastAPI backend should be running)

## Architecture

- **Frontend**: Next.js 14 with TypeScript
- **Styling**: Tailwind CSS
- **Icons**: Lucide React
- **API**: Proxies to FastAPI backend on port 8080

## API Integration

The frontend automatically proxies API calls to the FastAPI backend:
- `/api/search` → `http://localhost:8080/search`
- `/api/health` → `http://localhost:8080/health`
- `/api/collections` → `http://localhost:8080/collections`

## Development

```bash
# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build

# Start production server
npm start

# Lint code
npm run lint
```

## Environment

Make sure your FastAPI backend is running on port 8080 before starting the frontend.

The Next.js dev server runs on port 3002 by default.
