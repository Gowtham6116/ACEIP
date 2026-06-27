<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ACEIP - AI Customer Experience Intelligence Platform</title>

    <link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap" rel="stylesheet">

    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
</head>

<body>

    <!-- Mobile/Gmail Style Menu -->

    <div class="sidebar" id="sidebar">

        <div class="sidebar-header">
            <h2>ACEIP</h2>
        </div>

        <ul>

            <li>🏠 Home</li>

            <li>📊 AI Data Analyst</li>

            <li>📈 Analytics Explorer</li>

            <li>🧠 AI Data Scientist</li>

            <li>🎯 Prediction Engine</li>

            <li>💡 Business Advisor</li>

            <li>📄 Reports</li>

            <li>⚙ Settings</li>

        </ul>

    </div>

    <!-- Overlay -->

    <div class="overlay" id="overlay"></div>

    <!-- Navbar -->

    <nav>

        <div class="menu-btn" id="menuBtn">
            ☰
        </div>

        <div class="logo">
            ACEIP
        </div>

        <div class="profile">
            👤
        </div>

    </nav>

    <!-- Hero Section -->

    <section class="hero">

        <div class="hero-content">

            <h1>
                AI Customer Experience
                <br>
                Intelligence Platform
            </h1>

            <p>
                Transform Retail Data Into
                Actionable Business Intelligence
            </p>

        </div>

    </section>

    <!-- Data Source Selection -->

    <section class="cards-section">

        <div class="card">

            <div class="card-icon">🔗</div>

            <h2>Connect Platform</h2>

            <p>
                Connect Instamart, Blinkit,
                Zepto, Shop Websites,
                Customer Support Systems
                and Return Management Platforms.
            </p>

            <button>
                Connect Now
            </button>

        </div>

        <div class="card">

            <div class="card-icon">📂</div>

            <h2>Upload Demo Dataset</h2>

            <p>
                Upload CSV, Excel files
                or use sample datasets
                to explore ACEIP features.
            </p>

            <button>
                Upload Dataset
            </button>

        </div>

    </section>

    <!-- Stats Section -->

    <section class="stats">

        <div class="stat-card">
            <h3>12,450+</h3>
            <p>Customers Analyzed</p>
        </div>

        <div class="stat-card">
            <h3>1,204</h3>
            <p>Risk Customers</p>
        </div>

        <div class="stat-card">
            <h3>₹12.4L</h3>
            <p>Revenue Protected</p>
        </div>

        <div class="stat-card">
            <h3>32,100</h3>
            <p>Predictions Generated</p>
        </div>

    </section>

    <!-- Floating AI Assistant -->

    <div class="chat-button">

        💬

    </div>

    <script src="{{ url_for('static', filename='js/script.js') }}"></script>

</body>
</html>