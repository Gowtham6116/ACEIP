from flask import Flask, render_template, request
import pandas as pd
import webbrowser
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import plotly.express as px
from agents.analyst_agent import analyze_dataset
from flask import request, jsonify
from flask import redirect
import sqlite3
import os
import numpy as np
import sqlite3
import joblib
from datetime import datetime
from flask import send_file
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestRegressor
from sklearn.tree import DecisionTreeRegressor
from sklearn.neighbors import KNeighborsRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import accuracy_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import confusion_matrix
import seaborn as sns
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    ConfusionMatrixDisplay
)
import matplotlib.pyplot as plt

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DB_PATH = os.path.join(BASE_DIR, "database.db")

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    jsonify
)

app = Flask(
    __name__,
    template_folder="templates"
)
app.secret_key = "aceip_secret_key"
@app.route("/")
def home():

    if "user_id" not in session:
        return redirect("/login")

    return render_template(
        "index.html",
        user_name=session["user_name"]
    )
@app.route("/download_cleaned")
def download_cleaned():

    return send_file(
        "data/cleaned_dataset.csv",
        as_attachment=True
    )

@app.route("/upload")
def upload():
    return render_template("upload_dataset.html")

@app.route("/analyze", methods=["POST"])
def analyze():

    file = request.files["file"]

    if file.filename.endswith(".csv"):
        df = pd.read_csv(file)

    elif file.filename.endswith(".xlsx"):
        df = pd.read_excel(file)

    else:
        return "Unsupported File Format"

    # Save dataset
    df.to_csv("data/current_dataset.csv", index=False)

    # Save upload history
    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO datasets
        (user_id,file_name,upload_date)
        VALUES(?,?,?)
        """,
        (
            session["user_id"],
            file.filename,
            datetime.now().strftime("%d-%m-%Y")
        )
    )

    conn.commit()
    print("DATASET SAVED:", file.filename)
    conn.close()

    rows = df.shape[0]
    columns = df.shape[1]

    missing_values = int(df.isnull().sum().sum())
    duplicates = int(df.duplicated().sum())

    quality_score = round(
        ((rows * columns - missing_values) /
        (rows * columns)) * 100,
        2
    )

    return render_template(
        "analyst.html",
        rows=rows,
        columns=columns,
        missing=missing_values,
        duplicates=duplicates,
        quality=quality_score
    )

@app.route("/analytics")
def analytics():

    df = pd.read_csv("data/current_dataset.csv")

    numeric_cols = df.select_dtypes(include="number").columns

    chart = ""

    if len(numeric_cols) > 0:

        fig = px.histogram(
            df,
            x=numeric_cols[0],
            title=f"Distribution of {numeric_cols[0]}"
        )

        fig.update_layout(
            height=450,
            autosize=True,
            paper_bgcolor="#1e293b",
            plot_bgcolor="#1e293b",
            font_color="white",
            margin=dict(l=20, r=20, t=50, b=20)
        )

        chart = fig.to_html(
            full_html=False,
            config={"responsive": True}
        )

    insights = analyze_dataset(df)

    return render_template(
        "analytics.html",
        chart=chart,
        columns=df.columns.tolist(),
        rows=df.shape[0],
        insights=insights
    )

@app.route("/profile")
def profile():

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT name,email
        FROM users
        WHERE id=?
        """,
        (session["user_id"],)
    )

    user = cursor.fetchone()

    cursor.execute(
        """
        SELECT COUNT(*)
        FROM datasets
        WHERE user_id=?
        """,
        (session["user_id"],)
    )

    dataset_count = cursor.fetchone()[0]

    cursor.execute(
        """
        SELECT COUNT(*)
        FROM downloads
        WHERE user_id=?
        """,
        (session["user_id"],)
    )

    download_count = cursor.fetchone()[0]

    conn.close()

    return render_template(
        "profile.html",
        user=user,
        dataset_count=dataset_count,
        download_count=download_count
    )


@app.route("/downloads")
def downloads():

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT file_name, download_date
        FROM downloads
        WHERE user_id=?
        ORDER BY id DESC
        """,
        (session["user_id"],)
    )

    files = cursor.fetchall()

    conn.close()

    return render_template(
        "downloads.html",
        files=files
    )




@app.route("/numerical")
def numerical():

    df = pd.read_csv("data/current_dataset.csv")

    numeric_cols = df.select_dtypes(include="number")

    stats = []

    for col in numeric_cols.columns:

        stats.append({

            "column": col,

            "mean": round(df[col].mean(),2),

            "median": round(df[col].median(),2),

            "min": round(df[col].min(),2),

            "max": round(df[col].max(),2),

            "std": round(df[col].std(),2)

        })

    return render_template(
        "numerical_analysis.html",
        stats=stats
    )


@app.route("/chat", methods=["POST"])
def chat():

    user_message = request.json["message"].lower()

    if any(word in user_message for word in ["upload", "dataset", "csv", "excel"]):

        reply = """
        To upload a dataset:

        1. Go to Upload Dataset page.
        2. Select a CSV or Excel file.
        3. Click Analyze Dataset.
        4. ACEIP will generate insights automatically.
        """

    elif any(word in user_message for word in ["analytics", "graph", "chart"]):

        reply = """
        Analytics Explorer helps you:

        • Explore graphs
        • View data distributions
        • Analyze trends
        • Generate AI insights
        """

    elif any(word in user_message for word in ["numerical", "mean", "median", "statistics"]):

        reply = """
        Numerical Analysis provides:

        • Mean
        • Median
        • Mode
        • Standard Deviation
        • Variance
        • Min & Max values
        """

    elif any(word in user_message for word in ["model", "train", "machine learning"]):

        reply = """
        AI Data Scientist will help:

        • Select features
        • Train models
        • Compare algorithms
        • Generate predictions
        """

    elif any(word in user_message for word in ["prediction", "predict"]):

        reply = """
        Prediction Engine forecasts:

        • Customer Frustration
        • Risk Levels
        • Future customer behaviour
        """

    elif any(word in user_message for word in ["hello", "hi", "hey"]):

        reply = """
        Hello 👋

        I am ACEIP Support Assistant.

        Ask me about:
        • Dataset Upload
        • Analytics
        • Numerical Analysis
        • Model Training
        • Predictions
        """

    else:

        reply = """
        I couldn't understand that request.

        Try asking about:

        • Upload Dataset
        • Analytics Explorer
        • Numerical Analysis
        • Model Training
        • Prediction Engine
        """

    return jsonify({
        "reply": reply
    })

@app.route("/correlation")
def correlation():

    df = pd.read_csv("data/current_dataset.csv")

    numeric_df = df.select_dtypes(include="number")

    if numeric_df.shape[1] < 2:
        return "Need at least 2 numeric columns for correlation analysis"

    corr = numeric_df.corr()

    fig = px.imshow(
        corr,
        text_auto=True,
        aspect="auto",
        title="Correlation Heatmap"
    )

    chart = fig.to_html(full_html=False)

    return render_template(
        "correlation_analysis.html",
        chart=chart
    )


@app.route("/category")
def category():

    df = pd.read_csv("data/current_dataset.csv")

    category_cols = df.select_dtypes(include="object").columns.tolist()

    chart = ""

    if len(category_cols) > 0:

        counts = df[category_cols[0]].value_counts().head(10)

        fig = px.pie(
            values=counts.values,
            names=counts.index,
            title=f"Top Categories - {category_cols[0]}"
        )

        fig.update_layout(
            paper_bgcolor="#1e293b",
            plot_bgcolor="#1e293b",
            font_color="white"
        )

        chart = fig.to_html(full_html=False)

    return render_template(
        "category_analysis.html",
        columns=category_cols,
        chart=chart
    )

@app.route("/missing")
def missing():

    df = pd.read_csv("data/current_dataset.csv")

    missing_data = []

    for col in df.columns:

        count = int(df[col].isnull().sum())

        percent = round((count / len(df)) * 100, 2)

        missing_data.append({
            "column": col,
            "count": count,
            "percent": percent
        })

    total_missing = int(df.isnull().sum().sum())

    return render_template(
        "missing_values.html",
        missing_data=missing_data,
        total_missing=total_missing
    )

@app.route("/insights")
def insights():

    df = pd.read_csv("data/current_dataset.csv")

    insights = analyze_dataset(df)

    return render_template(
        "ai_insights.html",
        insights=insights
    )

@app.route("/frustration")
def frustration():

    df = pd.read_csv("data/current_dataset.csv")

    risk_count = {
        "Low Risk": 0,
        "Medium Risk": 0,
        "High Risk": 0
    }

    for _, row in df.iterrows():

        score = 0

        if "Complaint_Count" in df.columns:
            score += row["Complaint_Count"]

        if "Return_Count" in df.columns:
            score += row["Return_Count"]

        if "Delivery_Rating" in df.columns:
            score += (5 - row["Delivery_Rating"])

        if score >= 8:
            risk_count["High Risk"] += 1

        elif score >= 4:
            risk_count["Medium Risk"] += 1

        else:
            risk_count["Low Risk"] += 1

    fig = px.pie(
        values=list(risk_count.values()),
        names=list(risk_count.keys()),
        title="Customer Frustration Risk"
    )

    chart = fig.to_html(full_html=False)

    return render_template(
        "frustration_analysis.html",
        chart=chart,
        risk_count=risk_count
    )

@app.route("/cleaning")
def cleaning():

    df = pd.read_csv("data/current_dataset.csv")

    rows = df.shape[0]

    missing = int(df.isnull().sum().sum())

    duplicates = int(df.duplicated().sum())

    return render_template(
        "data_cleaning.html",
        rows=rows,
        missing=missing,
        duplicates=duplicates
    )
@app.route("/auto_clean")
def auto_clean():

    # Read original dataset
    original_df = pd.read_csv(
        "data/current_dataset.csv"
    )

    original_rows = original_df.shape[0]

    df = original_df.copy()

    # Fill missing values

    for col in df.columns:

        if df[col].dtype == "object":

            if not df[col].mode().empty:

                df[col] = df[col].fillna(
                    df[col].mode()[0]
                )

        else:

            df[col] = df[col].fillna(
                df[col].mean()
            )

    # Count duplicates before removing

    duplicates_removed = int(
        df.duplicated().sum()
    )

    # Remove duplicates

    df = df.drop_duplicates()

    final_rows = df.shape[0]

    # Save cleaned dataset

    if os.path.exists(
        "data/cleaned_dataset.csv"
    ):
        os.remove(
            "data/cleaned_dataset.csv"
        )

    df.to_csv(
        "data/cleaned_dataset.csv",
        index=False
    )

    return render_template(
        "cleaning_result.html",
        original_rows=original_rows,
        duplicates_removed=duplicates_removed,
        final_rows=final_rows
    )
    
@app.route("/remove_missing")
def remove_missing():

    df = pd.read_csv("data/current_dataset.csv")

    df = df.dropna()

    df.to_csv("data/current_dataset.csv", index=False)

    return redirect("/cleaning")


@app.route("/remove_duplicates")
def remove_duplicates():

    df = pd.read_csv("data/current_dataset.csv")

    df = df.drop_duplicates()

    df.to_csv("data/current_dataset.csv", index=False)

    return redirect("/cleaning")

@app.route("/register")
def register():
    return render_template("register.html")


@app.route("/register_user", methods=["POST"])
def register_user():

    name = request.form["name"]

    email = request.form["email"]

    password = request.form["password"]

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO users(name,email,password)
        VALUES(?,?,?)
        """,
        (name,email,password)
    )

    conn.commit()

    conn.close()

    return redirect("/login")

@app.route("/login")
def login():
    return render_template("login.html")


@app.route("/login_user", methods=["POST"])
def login_user():

    email = request.form["email"]

    password = request.form["password"]

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT * FROM users
        WHERE email=? AND password=?
        """,
        (email,password)
    )

    user = cursor.fetchone()

    conn.close()

    if user:

        session["user_id"] = user[0]

        session["user_name"] = user[1]

        return redirect("/")

    return "Invalid Email or Password"

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/login")

@app.route("/datasets")
def datasets():

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT file_name, upload_date
        FROM datasets
        WHERE user_id=?
        ORDER BY id DESC
        """,
        (session["user_id"],)
    )

    datasets = cursor.fetchall()

    conn.close()

    return render_template(
        "datasets.html",
        datasets=datasets
    )

@app.route("/settings")
def settings():

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT name,email
        FROM users
        WHERE id=?
        """,
        (session["user_id"],)
    )

    user = cursor.fetchone()

    conn.close()

    return render_template(
        "settings.html",
        user=user
    )

@app.route("/data_scientist")
def data_scientist():

    df = pd.read_csv("data/current_dataset.csv")

    columns = df.columns.tolist()

    return render_template(
        "data_scientist.html",
        columns=columns
    )

@app.route("/clean_dataset_center")
def clean_dataset_center():

    df = pd.read_csv("data/current_dataset.csv")

    missing = int(df.isnull().sum().sum())

    duplicates = int(df.duplicated().sum())

    quality_score = max(
        0,
        100 - missing - duplicates
    )

    return render_template(
        "clean_dataset_center.html",
        missing=missing,
        duplicates=duplicates,
        quality_score=quality_score
    )


@app.route("/train_model", methods=["POST"])
def train_model():

    import os
    import matplotlib.pyplot as plt
    import seaborn as sns

    from sklearn.metrics import (
        accuracy_score,
        precision_score,
        recall_score,
        f1_score,
        confusion_matrix,
        mean_absolute_error,
        mean_squared_error,
        r2_score
    )

    os.makedirs("models", exist_ok=True)
    os.makedirs("static", exist_ok=True)

    target = request.form["target"]
    algorithm = request.form["algorithm"]

    with open("models/target_column.txt", "w") as f:
        f.write(target)

    df = pd.read_csv("data/ml_dataset.csv")

    # Encode categorical columns
    for col in df.select_dtypes(include="object").columns:

        encoder = LabelEncoder()

        df[col] = encoder.fit_transform(
            df[col].astype(str)
        )

    if target not in df.columns:

        return f"""
        Target column '{target}' not found.

        Available Columns:

        {df.columns.tolist()}
        """

    X = df.drop(columns=[target])
    y = df[target]

    joblib.dump(
        X.columns.tolist(),
        "models/feature_columns.pkl"
    )

    # Detect Problem Type
    if y.nunique() <= 20:

        problem_type = "Classification"

    else:

        problem_type = "Regression"

    print("Problem Type:", problem_type)

    X_train, X_test, y_train, y_test = train_test_split(

        X,
        y,

        test_size=0.20,

        random_state=42

    )

    # Select Model
    if problem_type == "Classification":

        if algorithm == "Random Forest":

            model = RandomForestClassifier()

        elif algorithm == "Decision Tree":

            model = DecisionTreeClassifier()

        elif algorithm == "KNN":

            model = KNeighborsClassifier()

        else:

            model = LogisticRegression(
                max_iter=1000
            )

    else:

        if algorithm == "Random Forest":

            model = RandomForestRegressor()

        elif algorithm == "Decision Tree":

            model = DecisionTreeRegressor()

        elif algorithm == "KNN":

            model = KNeighborsRegressor()

        else:

            model = LinearRegression()

    # Train
    model.fit(
        X_train,
        y_train
    )

    # Feature Importance
    if (
        algorithm in ["Random Forest", "Decision Tree"]
        and hasattr(model, "feature_importances_")
    ):

        importance = model.feature_importances_

        feature_df = pd.DataFrame({

            "Feature": X.columns,

            "Importance": importance

        })

        feature_df = feature_df.sort_values(
            by="Importance",
            ascending=False
        )

        plt.figure(figsize=(12,6))

        plt.bar(
            feature_df["Feature"][:10],
            feature_df["Importance"][:10]
        )

        plt.xticks(rotation=45)

        plt.title("Top 10 Feature Importance")

        plt.tight_layout()

        plt.savefig(
            "static/feature_importance.png"
        )

        plt.close()

    joblib.dump(
        model,
        "models/trained_model.pkl"
    )

    predictions = model.predict(X_test)

      # ===========================================
    # Classification Metrics
    # ===========================================

    if problem_type == "Classification":

        cm = confusion_matrix(
            y_test,
            predictions
        )

        plt.figure(figsize=(6,5))

        sns.heatmap(
            cm,
            annot=True,
            fmt="d",
            cmap="Blues"
        )

        plt.title("Confusion Matrix")
        plt.xlabel("Predicted")
        plt.ylabel("Actual")

        plt.tight_layout()

        plt.savefig(
            "static/confusion_matrix.png"
        )

        plt.close()

        joblib.dump(
            cm,
            "models/confusion_matrix.pkl"
        )

        accuracy = round(
            accuracy_score(
                y_test,
                predictions
            ) * 100,
            2
        )

        precision = round(
            precision_score(
                y_test,
                predictions,
                average="weighted",
                zero_division=0
            ) * 100,
            2
        )

        recall = round(
            recall_score(
                y_test,
                predictions,
                average="weighted",
                zero_division=0
            ) * 100,
            2
        )

        f1 = round(
            f1_score(
                y_test,
                predictions,
                average="weighted",
                zero_division=0
            ) * 100,
            2
        )

        performance = {

            "accuracy": accuracy,

            "precision": precision,

            "recall": recall,

            "f1": f1

        }

        joblib.dump(
            performance,
            "models/performance.pkl"
        )

    # ===========================================
    # Regression Metrics
    # ===========================================

    else:

        mae = round(
            mean_absolute_error(
                y_test,
                predictions
            ),
            2
        )

        mse = round(
            mean_squared_error(
                y_test,
                predictions
            ),
            2
        )

        rmse = round(
            np.sqrt(mse),
            2
        )

        r2 = round(
            r2_score(
                y_test,
                predictions
            ),
            2
        )

        performance = {

            "mae": mae,

            "mse": mse,

            "rmse": rmse,

            "r2": r2

        }

        joblib.dump(
            performance,
            "models/performance.pkl"
        )

        accuracy = r2

    # ===========================================
    # Render Result Page
    # ===========================================

    return render_template(

        "model_result.html",

        accuracy=accuracy,

        algorithm=algorithm,

        target=target,

        problem_type=problem_type,

        rows=len(df),

        features=len(X.columns)

    )




@app.route("/upload_ml_dataset", methods=["POST"])
def upload_ml_dataset():

    file = request.files["dataset"]

    file.save("data/ml_dataset.csv")

    df = pd.read_csv("data/ml_dataset.csv")

    print(df.columns.tolist())

    columns = df.columns.tolist()

    return render_template(
        "train_model.html",
        columns=columns
    )

from flask import send_file

@app.route("/download_model")
def download_model():

    return send_file(
        "models/trained_model.pkl",
        as_attachment=True
    )

@app.route("/prediction")
def prediction():

    return render_template(
        "prediction.html"
    )

@app.route("/predict_dataset", methods=["POST"])
def predict_dataset():

    print("STEP 1")

    file = request.files["dataset"]

    print("STEP 2")

    file.save(
        "data/predict_dataset.csv"
    )

    print("STEP 3")

    model = joblib.load(
        "models/trained_model.pkl"
    )

    print("STEP 4")

    df = pd.read_csv(
        "data/predict_dataset.csv"
    )

    print("STEP 5")

    

    for col in df.select_dtypes(
        include="object"
    ).columns:

        encoder = LabelEncoder()

        df[col] = encoder.fit_transform(
            df[col].astype(str)
        )

    print("STEP 6")
    # Match prediction columns with training columns

    feature_columns = model.feature_names_in_

    for col in feature_columns:
        if col not in df.columns:
            df[col] = 0

    df = df[feature_columns]

    predictions = model.predict(df)

    print("STEP 7")

    df["Prediction"] = predictions


    prediction_counts = pd.Series(predictions).value_counts().sort_index()
    plt.figure(figsize=(12,6))
    plt.bar(
    prediction_counts.index.astype(str),
    prediction_counts.values
)

    plt.title(
        "Prediction Distribution",
        fontsize=16
)

    plt.xlabel("Prediction")
    plt.ylabel("Count")

    plt.tight_layout()

    plt.savefig(
        "static/prediction_distribution.png",
    bbox_inches="tight"
)

    plt.close('all')

    df.to_csv(
        "data/predictions.csv",
        index=False
    )

    total_predictions = len(predictions)

    prediction_average = round(
        predictions.mean(),
        2
    )

    prediction_min = predictions.min()
    prediction_max = predictions.max()

    print("STEP 8")
    insights = []

    insights.append(
        f"Total records analyzed: {total_predictions}"
)

    insights.append(
        f"Average prediction value: {prediction_average}"
)

    insights.append(
        f"Minimum prediction value: {prediction_min}"
)

    insights.append(
        f"Maximum prediction value: {prediction_max}"
)

    if prediction_average > 2:
        insights.append(
            "High average prediction detected."
    )
    else:
        insights.append(
            "Prediction values remain relatively low."
    )
        insights = [
    "Total records analyzed: " + str(total_predictions),
    "Average prediction value: " + str(prediction_average),
    "Minimum prediction value: " + str(prediction_min),
    "Maximum prediction value: " + str(prediction_max),
]

    print("INSIGHTS =", insights)
    return render_template(
        "prediction_result.html",
        total=total_predictions,
        avg=prediction_average,
        minimum=prediction_min,
        maximum=prediction_max,
        insights=insights
    )

@app.route("/download_predictions")
def download_predictions():

    return send_file(
        "data/predictions.csv",
        as_attachment=True
    )

@app.route("/model_explorer")
def model_explorer():

    return render_template(
        "model_explorer.html"
    )

@app.route("/feature_importance")
def feature_importance():

    return "<h1>Feature Importance Page</h1>"


@app.route("/confusion_matrix")
def confusion_matrix_page():

    return "<h1>Confusion Matrix Page</h1>"


@app.route("/performance_metrics")
def performance_metrics():

    return "<h1>Performance Metrics Page</h1>"



@app.route("/performance_dashboard")
def performance_dashboard():

    performance = joblib.load(
        "models/performance.pkl"
    )

    if "accuracy" in performance:

        return render_template(
            "performance_dashboard.html",
            problem_type="Classification",
            accuracy=performance["accuracy"],
            precision=performance["precision"],
            recall=performance["recall"],
            f1=performance["f1"]
        )

    else:

        return render_template(
            "performance_dashboard.html",
            problem_type="Regression",
            mae=performance["mae"],
            mse=performance["mse"],
            rmse=performance["rmse"],
            r2=performance["r2"]
        )

import os

@app.route("/confusion_dashboard")
def confusion_dashboard():

    if not os.path.exists("models/confusion_matrix.pkl"):

        return """
        <h2>
        Confusion Matrix is only available for Classification Models.
        </h2>
        """

    cm = joblib.load(
        "models/confusion_matrix.pkl"
    )

    return render_template(
        "confusion_dashboard.html",
        tp=cm[1][1],
        tn=cm[0][0],
        fp=cm[0][1],
        fn=cm[1][0]
    )

@app.route("/feature_importance_dashboard")
def feature_importance_dashboard():
    return render_template(
        "feature_importance_dashboard.html"
    )

    

@app.route("/model_summary")
def model_summary():

    target = open(
        "models/target_column.txt"
    ).read()

    model = joblib.load(
        "models/trained_model.pkl"
    )

    features = joblib.load(
        "models/feature_columns.pkl"
    )

    return render_template(
        "model_summary.html",
        target=target,
        algorithm=model.__class__.__name__,
        features=len(features)
    )

@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")



# ============================================
# REPORTS CENTER
# ============================================


# --------------------------------------------
# Reports Page
# --------------------------------------------

@app.route("/reports")
def reports():

    return render_template(
        "reports.html"
    )


# --------------------------------------------
# Dataset Report
# --------------------------------------------

@app.route("/download_dataset_report")
def download_dataset_report():

    df = pd.read_csv("data/ml_dataset.csv")

    report = df.describe(include="all")

    import os

    os.makedirs("reports", exist_ok=True)

    report_path = os.path.join(
        "reports",
        "dataset_report.csv"
    )

    report.to_csv(report_path)

    return send_file(
        report_path,
        as_attachment=True
    )


# --------------------------------------------
# Model Report
# --------------------------------------------

@app.route("/download_model_report")
def download_model_report():

    model = joblib.load(
        "models/trained_model.pkl"
    )

    import os

    os.makedirs("reports", exist_ok=True)

    report_path = os.path.join(
        "reports",
        "model_report.txt"
    )

    with open(report_path, "w") as f:

        f.write(str(model))

    return send_file(
        report_path,
        as_attachment=True
    )


# --------------------------------------------
# Performance Report
# --------------------------------------------

@app.route("/download_performance")
def download_performance():

    performance = joblib.load(
        "models/performance.pkl"
    )

    import os

    os.makedirs("reports", exist_ok=True)

    report_path = os.path.join(
        "reports",
        "performance_report.txt"
    )

    with open(report_path, "w") as f:

        for key, value in performance.items():

            f.write(f"{key} : {value}\n")

    return send_file(
        report_path,
        as_attachment=True
    )


# --------------------------------------------
# Business Report
# --------------------------------------------

@app.route("/download_business")
def download_business():

    df = pd.read_csv(
        "data/ml_dataset.csv"
    )

    business = pd.DataFrame({

        "Total Customers":[
            df["Customer_ID"].nunique()
        ],

        "Revenue":[
            df["Order_Value"].sum()
        ],

        "Average Rating":[
            df["Product_Rating"].mean()
        ],

        "Complaints":[
            df["Complaint_Count"].sum()
        ],

        "Returns":[
            df["Return_Count"].sum()
        ]

    })

    import os

    os.makedirs("reports", exist_ok=True)

    report_path = os.path.join(
        "reports",
        "business_report.csv"
    )

    business.to_csv(
        report_path,
        index=False
    )

    return send_file(
        report_path,
        as_attachment=True
    )

# ============================================
# Business Advisor
# ============================================

@app.route("/business_advisor")
def business_advisor():

    import pandas as pd

    try:

        df = pd.read_csv("data/master_customer_data.csv")

    except:

        df = pd.read_csv("data/ml_dataset.csv")


    # ----------------------------------------
    # KPIs
    # ----------------------------------------

    total_customers = df["Customer_ID"].nunique()

    revenue = round(
        df["Order_Value"].sum(),
        2
    )

    avg_order = round(
        df["Order_Value"].mean(),
        2
    )

    delivery = round(
        df["Delivery_Rating"].mean(),
        2
    )

    product = round(
        df["Product_Rating"].mean(),
        2
    )

    complaints = int(
        df["Complaint_Count"].sum()
    )

    returns = int(
        df["Return_Count"].sum()
    )


    # ----------------------------------------
    # Satisfaction
    # ----------------------------------------

    satisfaction = round(

        (
            df["Product_Rating"].mean()

            +

            df["Delivery_Rating"].mean()

        ) / 2 * 20,

        2

    )


    # ----------------------------------------
    # High Risk Customers
    # ----------------------------------------

    if "Risk_Level" in df.columns:

        high_risk = len(

            df[
                df["Risk_Level"] == "High"
            ]

        )

    else:

        high_risk = len(

            df[
                df["Return_Count"] >= 3
            ]

        )


    # ----------------------------------------
    # AI Recommendation
    # ----------------------------------------

    recommendation1 = (

        "Increase stock for high-selling products."

    )

    recommendation2 = (

        "Customers with frequent returns should receive quality inspection."

    )

    recommendation3 = (

        "Improve delivery speed to increase customer satisfaction."

    )

    recommendation4 = (

        "Monitor customers with repeated complaints for proactive support."

    )


    return render_template(

        "business_advisor.html",

        total_customers=total_customers,

        revenue=revenue,

        avg_order=avg_order,

        delivery=delivery,

        product=product,

        complaints=complaints,

        returns=returns,

        satisfaction=satisfaction,

        high_risk=high_risk,

        recommendation1=recommendation1,

        recommendation2=recommendation2,

        recommendation3=recommendation3,

        recommendation4=recommendation4

    )

import webbrowser

if __name__ == "__main__":

    webbrowser.open(
        "http://127.0.0.1:5000"
    )

    app.run(
    host="127.0.0.1",
    port=5000,
    debug=True,
    use_reloader=False
)