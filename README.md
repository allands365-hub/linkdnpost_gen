# 🚀 LinkedIn Post Generator

A full-fledged LLM wrapper application that generates professional LinkedIn posts using AI. Built with React frontend, FastAPI backend, and Supabase for data storage.

## ✨ Features

- **AI-Powered Content Generation**: Uses Groq's LLM API to generate engaging LinkedIn posts
- **Style Customization**: Choose from Professional, Casual, Technical, or Inspirational styles
- **Post History**: Save and view your previously generated posts
- **Modern UI**: Beautiful, responsive interface built with React
- **Real-time Generation**: Fast API responses with loading states
- **Copy to Clipboard**: Easy sharing of generated content

## 🛠️ Tech Stack

### Backend
- **FastAPI**: Modern, fast web framework for building APIs
- **Groq**: High-performance LLM inference
- **Supabase**: PostgreSQL database with real-time capabilities
- **Python 3.8+**: Core programming language

### Frontend
- **React 18**: Modern UI library
- **Axios**: HTTP client for API calls
- **CSS3**: Modern styling with gradients and animations

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Node.js 16 or higher
- npm or yarn

### Installation

1. **Clone and setup the project:**
   ```bash
   cd Link_Gen
   ```

2. **Setup Python virtual environment:**
   ```bash
   # Activate virtual environment (Windows)
   .\venv\Scripts\Activate.ps1
   
   # Install Python dependencies
   pip install -r requirements.txt
   ```

3. **Setup Supabase Database:**
   - Go to your Supabase dashboard
   - Run the SQL commands from `supabase_setup.sql` in the SQL editor
   - Update your Supabase keys in `config.py` if needed

4. **Install React dependencies:**
   ```bash
   npm install
   ```

### Running the Application

1. **Start the Backend:**
   ```bash
   python start_backend.py
   ```
   The API will be available at `http://localhost:8000`

2. **Start the Frontend (in a new terminal):**
   ```bash
   npm start
   ```
   The app will open at `http://localhost:3000`

## 📖 API Documentation

Once the backend is running, visit `http://localhost:8000/docs` for interactive API documentation.

### Endpoints

- `POST /generate-post`: Generate a new LinkedIn post
- `GET /posts/{user_id}`: Get post history for a specific user
- `GET /posts`: Get all posts (for admin purposes)

## 🎯 Usage

1. **Enter Context**: Describe what you want to post about
2. **Choose Style**: Select from Professional, Casual, Technical, or Inspirational
3. **Generate**: Click "Generate Post" to create your LinkedIn content
4. **Copy & Share**: Use the copy button to share your generated post
5. **View History**: Check your previous posts in the history section

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the root directory:

```env
SUPABASE_URL=your_supabase_url
SUPABASE_ANON_KEY=your_supabase_anon_key
SUPABASE_SERVICE_ROLE_KEY=your_supabase_service_role_key
GROQ_API_KEY=your_groq_api_key
```

### Customizing the AI Prompt

Edit the `LINKEDIN_SYSTEM_PROMPT` in `main.py` to customize how the AI generates posts.

## 🗄️ Database Schema

The application uses a single table `linkedin_posts` with the following structure:

```sql
CREATE TABLE linkedin_posts (
    id SERIAL PRIMARY KEY,
    post_id VARCHAR(255) UNIQUE NOT NULL,
    context TEXT NOT NULL,
    generated_post TEXT NOT NULL,
    user_id VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

## 🚀 Deployment

### Backend Deployment
- Deploy to services like Heroku, Railway, or AWS
- Set environment variables in your deployment platform
- Ensure your Supabase database is accessible

### Frontend Deployment
- Build the React app: `npm run build`
- Deploy to Vercel, Netlify, or any static hosting service
- Update the API URL in `src/App.js` for production

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open source and available under the MIT License.

## 🆘 Support

If you encounter any issues:

1. Check the console for error messages
2. Ensure all dependencies are installed
3. Verify your API keys are correct
4. Check that Supabase is properly configured

## 🔮 Future Enhancements

- User authentication and profiles
- Post templates and categories
- Social media scheduling
- Analytics and engagement tracking
- Multi-language support
- Advanced prompt customization

---

**Happy Posting! 🎉**
