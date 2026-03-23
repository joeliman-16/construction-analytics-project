"""
Construction Project Delay Prediction Model
Builds machine learning models to predict project delays
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import mean_squared_error, r2_score, accuracy_score, classification_report
from sklearn.metrics import confusion_matrix, roc_auc_score, roc_curve
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

def load_and_prepare_data():
    """Load and prepare data for modeling"""
    print("Loading and preparing data for modeling...")
    
    # Load cleaned data
    try:
        df = pd.read_csv('../data/cleaned_construction_data.csv')
        print(f"Data loaded successfully. Shape: {df.shape}")
    except FileNotFoundError:
        print("Error: Cleaned data file not found!")
        return None, None, None, None
    
    # Feature selection for modeling
    features = ['project_type', 'location', 'contractor', 'budget_cost_k', 
                'planned_duration_days', 'risk_level', 'start_year', 'start_month',
                'start_quarter', 'labor_cost_k', 'material_cost_k']
    
    # Target variables
    regression_target = 'delay_days'
    classification_target = 'delay_category'
    
    # Prepare feature matrix
    X = df[features].copy()
    y_reg = df[regression_target].copy()
    y_clf = df[classification_target].copy()
    
    print(f"Features selected: {len(features)}")
    print(f"Regression target: {regression_target}")
    print(f"Classification target: {classification_target}")
    
    return X, y_reg, y_clf, df

def encode_categorical_features(X):
    """Encode categorical features using Label Encoding"""
    print("Encoding categorical features...")
    
    X_encoded = X.copy()
    label_encoders = {}
    
    categorical_columns = ['project_type', 'location', 'contractor', 'risk_level']
    
    for col in categorical_columns:
        le = LabelEncoder()
        X_encoded[col] = le.fit_transform(X_encoded[col].astype(str))
        label_encoders[col] = le
        print(f"Encoded {col}: {len(le.classes_)} unique values")
    
    return X_encoded, label_encoders

def split_data(X, y_reg, y_clf, test_size=0.2, random_state=42):
    """Split data into training and testing sets"""
    print("Splitting data into train and test sets...")
    
    # Split for regression
    X_train_reg, X_test_reg, y_train_reg, y_test_reg = train_test_split(
        X, y_reg, test_size=test_size, random_state=random_state
    )
    
    # Split for classification
    X_train_clf, X_test_clf, y_train_clf, y_test_clf = train_test_split(
        X, y_clf, test_size=test_size, random_state=random_state
    )
    
    print(f"Regression - Train: {X_train_reg.shape}, Test: {X_test_reg.shape}")
    print(f"Classification - Train: {X_train_clf.shape}, Test: {X_test_clf.shape}")
    
    return (X_train_reg, X_test_reg, y_train_reg, y_test_reg,
            X_train_clf, X_test_clf, y_train_clf, y_test_clf)

def scale_features(X_train, X_test):
    """Scale numerical features"""
    print("Scaling numerical features...")
    
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    return X_train_scaled, X_test_scaled, scaler

def build_regression_models(X_train, X_test, y_train, y_test):
    """Build and evaluate regression models for delay prediction"""
    print("\n=== REGRESSION MODELS - DELAY PREDICTION ===")
    
    models = {
        'Linear Regression': LinearRegression(),
        'Random Forest': RandomForestRegressor(n_estimators=100, random_state=42)
    }
    
    results = {}
    
    for name, model in models.items():
        print(f"\nTraining {name}...")
        
        # Train model
        model.fit(X_train, y_train)
        
        # Make predictions
        y_pred = model.predict(X_test)
        
        # Evaluate model
        mse = mean_squared_error(y_test, y_pred)
        rmse = np.sqrt(mse)
        r2 = r2_score(y_test, y_pred)
        
        # Cross-validation
        cv_scores = cross_val_score(model, X_train, y_train, cv=5, scoring='neg_mean_squared_error')
        cv_rmse = np.sqrt(-cv_scores.mean())
        
        results[name] = {
            'model': model,
            'mse': mse,
            'rmse': rmse,
            'r2': r2,
            'cv_rmse': cv_rmse,
            'predictions': y_pred
        }
        
        print(f"MSE: {mse:.2f}")
        print(f"RMSE: {rmse:.2f}")
        print(f"R²: {r2:.3f}")
        print(f"CV RMSE: {cv_rmse:.2f}")
    
    return results

def build_classification_models(X_train, X_test, y_train, y_test):
    """Build and evaluate classification models for delay category prediction"""
    print("\n=== CLASSIFICATION MODELS - DELAY CATEGORY PREDICTION ===")
    
    # Encode target variable for classification
    le_target = LabelEncoder()
    y_train_encoded = le_target.fit_transform(y_train)
    y_test_encoded = le_target.transform(y_test)
    
    models = {
        'Logistic Regression': LogisticRegression(random_state=42, max_iter=1000),
        'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42)
    }
    
    results = {}
    
    for name, model in models.items():
        print(f"\nTraining {name}...")
        
        # Train model
        model.fit(X_train, y_train_encoded)
        
        # Make predictions
        y_pred = model.predict(X_test)
        y_pred_proba = model.predict_proba(X_test) if hasattr(model, 'predict_proba') else None
        
        # Evaluate model
        accuracy = accuracy_score(y_test_encoded, y_pred)
        
        # Cross-validation
        cv_scores = cross_val_score(model, X_train, y_train_encoded, cv=5, scoring='accuracy')
        
        results[name] = {
            'model': model,
            'accuracy': accuracy,
            'cv_accuracy': cv_scores.mean(),
            'predictions': y_pred,
            'predictions_proba': y_pred_proba,
            'target_encoder': le_target
        }
        
        print(f"Accuracy: {accuracy:.3f}")
        print(f"CV Accuracy: {cv_scores.mean():.3f}")
        print(f"\nClassification Report:")
        print(classification_report(y_test_encoded, y_pred, 
                                   target_names=le_target.classes_))
    
    return results

def hyperparameter_tuning(X_train, y_train):
    """Perform hyperparameter tuning for Random Forest"""
    print("\n=== HYPERPARAMETER TUNING ===")
    
    # For regression
    print("Tuning Random Forest Regressor...")
    rf_reg = RandomForestRegressor(random_state=42)
    
    param_grid_reg = {
        'n_estimators': [50, 100, 200],
        'max_depth': [10, 20, None],
        'min_samples_split': [2, 5, 10]
    }
    
    grid_search_reg = GridSearchCV(rf_reg, param_grid_reg, cv=3, 
                                  scoring='neg_mean_squared_error', n_jobs=-1)
    grid_search_reg.fit(X_train, y_train)
    
    print(f"Best parameters (Regression): {grid_search_reg.best_params_}")
    print(f"Best CV RMSE: {np.sqrt(-grid_search_reg.best_score_):.2f}")
    
    return grid_search_reg.best_estimator_

def feature_importance_analysis(model, feature_names, model_type='regression'):
    """Analyze and visualize feature importance"""
    print(f"\n=== FEATURE IMPORTANCE ANALYSIS ({model_type.upper()}) ===")
    
    if hasattr(model, 'feature_importances_'):
        importances = model.feature_importances_
        
        # Create DataFrame for visualization
        feature_importance_df = pd.DataFrame({
            'feature': feature_names,
            'importance': importances
        }).sort_values('importance', ascending=False)
        
        print("Top 10 Most Important Features:")
        print(feature_importance_df.head(10))
        
        # Plot feature importance
        plt.figure(figsize=(10, 6))
        sns.barplot(data=feature_importance_df.head(10), 
                   x='importance', y='feature', palette='viridis')
        plt.title(f'Top 10 Feature Importance - {model_type.title()}')
        plt.xlabel('Importance')
        plt.ylabel('Features')
        plt.tight_layout()
        plt.savefig(f'../outputs/visualizations/feature_importance_{model_type}.png', 
                   dpi=300, bbox_inches='tight')
        plt.show()
        
        return feature_importance_df
    else:
        print("Model does not support feature importance analysis")
        return None

def model_diagnostics(reg_results, clf_results, y_test_reg, y_test_clf):
    """Create diagnostic plots for model evaluation"""
    print("\n=== MODEL DIAGNOSTICS ===")
    
    # Regression diagnostics
    plt.figure(figsize=(15, 5))
    
    # Actual vs Predicted (Random Forest)
    plt.subplot(1, 3, 1)
    rf_pred = reg_results['Random Forest']['predictions']
    plt.scatter(y_test_reg, rf_pred, alpha=0.6)
    plt.plot([y_test_reg.min(), y_test_reg.max()], 
             [y_test_reg.min(), y_test_reg.max()], 'r--', lw=2)
    plt.xlabel('Actual Delay Days')
    plt.ylabel('Predicted Delay Days')
    plt.title('Random Forest: Actual vs Predicted')
    plt.grid(True, alpha=0.3)
    
    # Residuals plot
    plt.subplot(1, 3, 2)
    residuals = y_test_reg - rf_pred
    plt.scatter(rf_pred, residuals, alpha=0.6)
    plt.axhline(y=0, color='r', linestyle='--')
    plt.xlabel('Predicted Delay Days')
    plt.ylabel('Residuals')
    plt.title('Residuals Plot')
    plt.grid(True, alpha=0.3)
    
    # Residuals histogram
    plt.subplot(1, 3, 3)
    plt.hist(residuals, bins=30, alpha=0.7, edgecolor='black')
    plt.xlabel('Residuals')
    plt.ylabel('Frequency')
    plt.title('Residuals Distribution')
    plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('../outputs/visualizations/regression_diagnostics.png', 
               dpi=300, bbox_inches='tight')
    plt.show()
    
    # Classification confusion matrix
    if clf_results:
        plt.figure(figsize=(12, 5))
        
        # Random Forest Confusion Matrix
        plt.subplot(1, 2, 1)
        rf_clf = clf_results['Random Forest']
        le_target = rf_clf['target_encoder']
        cm = confusion_matrix(y_test_clf, le_target.inverse_transform(rf_clf['predictions']))
        
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                   xticklabels=le_target.classes_, yticklabels=le_target.classes_)
        plt.title('Random Forest Confusion Matrix')
        plt.xlabel('Predicted')
        plt.ylabel('Actual')
        
        # Feature importance comparison
        plt.subplot(1, 2, 2)
        reg_importance = reg_results['Random Forest']['model'].feature_importances_
        clf_importance = clf_results['Random Forest']['model'].feature_importances_
        
        feature_names = ['project_type', 'location', 'contractor', 'budget_cost_k', 
                        'planned_duration_days', 'risk_level', 'start_year', 'start_month',
                        'start_quarter', 'labor_cost_k', 'material_cost_k']
        
        x = np.arange(len(feature_names))
        width = 0.35
        
        plt.bar(x - width/2, reg_importance, width, label='Regression', alpha=0.7)
        plt.bar(x + width/2, clf_importance, width, label='Classification', alpha=0.7)
        
        plt.xlabel('Features')
        plt.ylabel('Importance')
        plt.title('Feature Importance: Regression vs Classification')
        plt.xticks(x, feature_names, rotation=45, ha='right')
        plt.legend()
        plt.tight_layout()
        
        plt.savefig('../outputs/visualizations/classification_diagnostics.png', 
                   dpi=300, bbox_inches='tight')
        plt.show()

def make_sample_predictions(model, scaler, label_encoders, sample_data):
    """Make predictions on sample data"""
    print("\n=== SAMPLE PREDICTIONS ===")
    
    # Prepare sample data
    sample_df = pd.DataFrame([sample_data])
    
    # Encode categorical features
    for col, encoder in label_encoders.items():
        if col in sample_df.columns:
            # Handle unseen categories
            if sample_df[col].iloc[0] not in encoder.classes_:
                # Use most frequent class
                sample_df[col] = encoder.classes_[0]
            sample_df[col] = encoder.transform(sample_df[col])
    
    # Scale features
    sample_scaled = scaler.transform(sample_df)
    
    # Make prediction
    prediction = model.predict(sample_scaled)[0]
    
    print(f"Sample Project Data:")
    for key, value in sample_data.items():
        print(f"  {key}: {value}")
    print(f"\nPredicted Delay: {prediction:.1f} days")
    
    return prediction

def generate_model_report(reg_results, clf_results):
    """Generate a comprehensive model report"""
    print("\n=== MODEL PERFORMANCE REPORT ===")
    
    report = []
    report.append("CONSTRUCTION PROJECT DELAY PREDICTION MODEL REPORT")
    report.append("=" * 60)
    
    # Regression results
    report.append("\nREGRESSION MODELS (Delay Days Prediction):")
    report.append("-" * 40)
    
    for name, result in reg_results.items():
        report.append(f"\n{name}:")
        report.append(f"  RMSE: {result['rmse']:.2f} days")
        report.append(f"  R²: {result['r2']:.3f}")
        report.append(f"  CV RMSE: {result['cv_rmse']:.2f} days")
    
    # Classification results
    if clf_results:
        report.append("\n\nCLASSIFICATION MODELS (Delay Category Prediction):")
        report.append("-" * 45)
        
        for name, result in clf_results.items():
            report.append(f"\n{name}:")
            report.append(f"  Accuracy: {result['accuracy']:.3f}")
            report.append(f"  CV Accuracy: {result['cv_accuracy']:.3f}")
    
    # Model recommendations
    report.append("\n\nRECOMMENDATIONS:")
    report.append("-" * 15)
    
    best_reg_model = min(reg_results.keys(), 
                        key=lambda x: reg_results[x]['rmse'])
    report.append(f"• Best Regression Model: {best_reg_model}")
    report.append(f"  RMSE: {reg_results[best_reg_model]['rmse']:.2f} days")
    
    if clf_results:
        best_clf_model = max(clf_results.keys(), 
                           key=lambda x: clf_results[x]['accuracy'])
        report.append(f"• Best Classification Model: {best_clf_model}")
        report.append(f"  Accuracy: {clf_results[best_clf_model]['accuracy']:.3f}")
    
    report.append("\n• Model can be used for:")
    report.append("  - Early delay risk assessment")
    report.append("  - Resource planning and allocation")
    report.append("  - Contractor performance prediction")
    report.append("  - Budget contingency planning")
    
    # Save report
    report_text = '\n'.join(report)
    with open('../outputs/model_performance_report.txt', 'w') as f:
        f.write(report_text)
    
    print(report_text)
    
    return report_text

def main():
    """Main function to execute the complete modeling pipeline"""
    print("Starting Construction Project Delay Prediction Modeling...")
    
    # Load and prepare data
    X, y_reg, y_clf, df = load_and_prepare_data()
    if X is None:
        return
    
    # Encode categorical features
    X_encoded, label_encoders = encode_categorical_features(X)
    
    # Split data
    (X_train_reg, X_test_reg, y_train_reg, y_test_reg,
     X_train_clf, X_test_clf, y_train_clf, y_test_clf) = split_data(
        X_encoded, y_reg, y_clf
    )
    
    # Scale features
    X_train_scaled, X_test_scaled, scaler = scale_features(X_train_reg, X_test_reg)
    
    # Build regression models
    reg_results = build_regression_models(X_train_scaled, X_test_scaled, 
                                        y_train_reg, y_test_reg)
    
    # Build classification models
    clf_results = build_classification_models(X_train_scaled, X_test_scaled,
                                             y_train_clf, y_test_clf)
    
    # Hyperparameter tuning
    best_model = hyperparameter_tuning(X_train_scaled, y_train_reg)
    
    # Feature importance analysis
    feature_names = X.columns.tolist()
    reg_importance = feature_importance_analysis(
        reg_results['Random Forest']['model'], feature_names, 'regression'
    )
    
    if clf_results:
        clf_importance = feature_importance_analysis(
            clf_results['Random Forest']['model'], feature_names, 'classification'
        )
    
    # Model diagnostics
    model_diagnostics(reg_results, clf_results, y_test_reg, y_test_clf)
    
    # Sample predictions
    sample_data = {
        'project_type': 'Commercial',
        'location': 'New York',
        'contractor': 'ABC Construction',
        'budget_cost_k': 5000,
        'planned_duration_days': 365,
        'risk_level': 'Medium',
        'start_year': 2024,
        'start_month': 6,
        'start_quarter': 2,
        'labor_cost_k': 3000,
        'material_cost_k': 2500
    }
    
    make_sample_predictions(best_model, scaler, label_encoders, sample_data)
    
    # Generate report
    model_report = generate_model_report(reg_results, clf_results)
    
    print("\nPredictive modeling completed successfully!")
    print("Model artifacts saved in outputs/visualizations/")
    
    return reg_results, clf_results, best_model

if __name__ == "__main__":
    regression_results, classification_results, best_model = main()
