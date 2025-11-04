"""
Fake Review Detection - Model Comparison Chart Generator
Generates publication-ready charts comparing Random Forest, Logistic Regression, and DistilBERT
"""

import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import pandas as pd
from pathlib import Path

# Set style for professional-looking charts
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.size'] = 11
plt.rcParams['axes.labelsize'] = 12
plt.rcParams['axes.titlesize'] = 14
plt.rcParams['xtick.labelsize'] = 10
plt.rcParams['ytick.labelsize'] = 10

# Create output directory
output_dir = Path(__file__).parent.parent / 'docs' / 'charts'
output_dir.mkdir(exist_ok=True)

# Model data
models_data = {
    'Model': ['Random Forest', 'Logistic Regression', 'DistilBERT'],
    'Accuracy': [89.0, 97.21, 95.0],
    'F1 Score': [88.0, 97.17, 94.0],
    'Training Time (min)': [30, 1.4, 75],
    'Inference Speed (samples/sec)': [500, 3194, 150],
    'Model Size (MB)': [516.57, 20, 268],
    'Cost per Million ($)': [10.67, 0.85, 67.68]
}

df = pd.DataFrame(models_data)

# Colors for each model
colors = ['#FF9800', '#4CAF50', '#2196F3']  # Orange, Green, Blue
model_colors = {'Random Forest': colors[0], 'Logistic Regression': colors[1], 'DistilBERT': colors[2]}

print("🎨 Generating comparison charts...")
print(f"📁 Output directory: {output_dir}\n")

# Chart 1: Accuracy Comparison
def chart_accuracy():
    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.bar(df['Model'], df['Accuracy'], color=colors, edgecolor='black', linewidth=1.5)
    
    # Add value labels on bars
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.2f}%',
                ha='center', va='bottom', fontweight='bold', fontsize=12)
    
    # Add horizontal line at 90% (industry baseline)
    ax.axhline(y=90, color='red', linestyle='--', linewidth=2, alpha=0.5, label='Industry Baseline (90%)')
    
    ax.set_ylabel('Accuracy (%)', fontweight='bold')
    ax.set_title('Model Accuracy Comparison - Test Set Performance', fontweight='bold', pad=20)
    ax.set_ylim(0, 105)
    ax.legend()
    ax.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_dir / '01_accuracy_comparison.png', dpi=300, bbox_inches='tight')
    print("✓ Chart 1: Accuracy Comparison")
    plt.close()

# Chart 2: F1 Score Comparison
def chart_f1_score():
    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.bar(df['Model'], df['F1 Score'], color=colors, edgecolor='black', linewidth=1.5)
    
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.2f}%',
                ha='center', va='bottom', fontweight='bold', fontsize=12)
    
    ax.set_ylabel('F1 Score (%)', fontweight='bold')
    ax.set_title('F1 Score - Balanced Performance Metric\n(Harmonic Mean of Precision & Recall)', 
                 fontweight='bold', pad=20)
    ax.set_ylim(0, 105)
    ax.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_dir / '02_f1_score_comparison.png', dpi=300, bbox_inches='tight')
    print("✓ Chart 2: F1 Score Comparison")
    plt.close()

# Chart 3: Training Time Comparison (Horizontal)
def chart_training_time():
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Reverse order for horizontal bars (best on top)
    sorted_df = df.sort_values('Training Time (min)', ascending=False)
    y_pos = np.arange(len(sorted_df))
    
    bars = ax.barh(y_pos, sorted_df['Training Time (min)'], 
                   color=[model_colors[m] for m in sorted_df['Model']], 
                   edgecolor='black', linewidth=1.5)
    
    # Add value labels inside bars
    for i, bar in enumerate(bars):
        width = bar.get_width()
        time_min = width
        time_hours = time_min / 60
        label = f'{time_min:.1f} min ({time_hours:.2f} hrs)' if time_min > 5 else f'{time_min:.1f} min'
        ax.text(width - width*0.05, bar.get_y() + bar.get_height()/2.,
                label, ha='right', va='center', fontweight='bold', fontsize=11, color='white')
    
    ax.set_yticks(y_pos)
    ax.set_yticklabels(sorted_df['Model'])
    ax.set_xlabel('Training Time (minutes)', fontweight='bold')
    ax.set_title('Model Training Time Comparison\n⬅️ Faster is Better', fontweight='bold', pad=20)
    ax.grid(axis='x', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_dir / '03_training_time_comparison.png', dpi=300, bbox_inches='tight')
    print("✓ Chart 3: Training Time Comparison")
    plt.close()

# Chart 4: Inference Speed Comparison
def chart_inference_speed():
    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.bar(df['Model'], df['Inference Speed (samples/sec)'], color=colors, 
                  edgecolor='black', linewidth=1.5)
    
    # Add value labels on bars
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(height):,}\nsamples/sec',
                ha='center', va='bottom', fontweight='bold', fontsize=10)
    
    ax.set_ylabel('Samples Processed Per Second', fontweight='bold')
    ax.set_title('Inference Speed - Production Performance\n⬆️ Higher is Better', 
                 fontweight='bold', pad=20)
    ax.set_yscale('log')  # Logarithmic scale to show large differences
    ax.grid(axis='y', alpha=0.3, which='both')
    
    # Add real-time equivalent annotations
    ax.text(0.02, 0.98, '💡 Logistic Regression can process\n1000 reviews in 0.31 seconds!', 
            transform=ax.transAxes, fontsize=10, verticalalignment='top',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    plt.tight_layout()
    plt.savefig(output_dir / '04_inference_speed_comparison.png', dpi=300, bbox_inches='tight')
    print("✓ Chart 4: Inference Speed Comparison")
    plt.close()

# Chart 5: Model Size Comparison (Donut Chart)
def chart_model_size():
    fig, ax = plt.subplots(figsize=(10, 8))
    
    sizes = df['Model Size (MB)']
    labels = df['Model']
    
    # Create donut chart
    wedges, texts, autotexts = ax.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%',
                                        startangle=90, pctdistance=0.85,
                                        wedgeprops=dict(width=0.5, edgecolor='white', linewidth=2))
    
    # Style percentage text
    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_fontweight('bold')
        autotext.set_fontsize(12)
    
    # Add size labels
    for i, (label, size) in enumerate(zip(labels, sizes)):
        texts[i].set_text(f'{label}\n{size:.1f} MB')
        texts[i].set_fontsize(11)
        texts[i].set_fontweight('bold')
    
    # Center text
    centre_circle = plt.Circle((0, 0), 0.70, fc='white')
    fig.gca().add_artist(centre_circle)
    ax.text(0, 0, f'Total:\n{sizes.sum():.1f} MB', ha='center', va='center',
            fontsize=14, fontweight='bold')
    
    ax.set_title('Model Storage Requirements', fontweight='bold', pad=20, fontsize=16)
    
    plt.tight_layout()
    plt.savefig(output_dir / '05_model_size_comparison.png', dpi=300, bbox_inches='tight')
    print("✓ Chart 5: Model Size Comparison")
    plt.close()

# Chart 6: Radar Chart (Multi-dimensional comparison)
def chart_radar():
    categories = ['Accuracy', 'Inference\nSpeed', 'Training\nSpeed', 'Memory\nEfficiency', 'Interpretability']
    
    # Normalize values to 0-100 scale
    data_normalized = {
        'Random Forest': [89, 60, 50, 20, 40],
        'Logistic Regression': [97.21, 100, 100, 100, 80],
        'DistilBERT': [95, 30, 10, 40, 20]
    }
    
    fig, ax = plt.subplots(figsize=(10, 10), subplot_kw=dict(projection='polar'))
    
    # Number of variables
    N = len(categories)
    angles = [n / float(N) * 2 * np.pi for n in range(N)]
    angles += angles[:1]
    
    # Plot each model
    for i, (model, values) in enumerate(data_normalized.items()):
        values += values[:1]  # Complete the circle
        ax.plot(angles, values, 'o-', linewidth=2, label=model, color=colors[i])
        ax.fill(angles, values, alpha=0.15, color=colors[i])
    
    # Fix axis to go in the right order
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(categories, fontsize=11, fontweight='bold')
    ax.set_ylim(0, 100)
    ax.set_yticks([20, 40, 60, 80, 100])
    ax.set_yticklabels(['20', '40', '60', '80', '100'], fontsize=9)
    ax.grid(True, alpha=0.3)
    
    ax.set_title('Comprehensive Model Comparison\n(5 Dimensions - Higher is Better)', 
                 fontweight='bold', pad=20, fontsize=14, y=1.08)
    ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1), fontsize=11)
    
    plt.tight_layout()
    plt.savefig(output_dir / '06_radar_chart_comparison.png', dpi=300, bbox_inches='tight')
    print("✓ Chart 6: Radar Chart (Multi-dimensional)")
    plt.close()

# Chart 7: Precision-Recall by Model
def chart_precision_recall():
    # Data for each model
    pr_data = {
        'Model': ['Random Forest', 'Random Forest', 'Logistic Regression', 'Logistic Regression', 
                  'DistilBERT', 'DistilBERT'],
        'Class': ['Fake', 'Genuine', 'Fake', 'Genuine', 'Fake', 'Genuine'],
        'Precision': [88.2, 89.9, 96.8, 97.6, 94.5, 95.3],
        'Recall': [89.8, 88.1, 97.5, 96.9, 95.2, 94.7]
    }
    pr_df = pd.DataFrame(pr_data)
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    x = np.arange(len(df['Model']))
    width = 0.2
    
    # Plot bars for Fake class
    fake_data = pr_df[pr_df['Class'] == 'Fake']
    ax.bar(x - width*1.5, fake_data['Precision'], width, label='Fake - Precision', 
           color='#FF5252', edgecolor='black', linewidth=1)
    ax.bar(x - width*0.5, fake_data['Recall'], width, label='Fake - Recall', 
           color='#FF8A80', edgecolor='black', linewidth=1)
    
    # Plot bars for Genuine class
    genuine_data = pr_df[pr_df['Class'] == 'Genuine']
    ax.bar(x + width*0.5, genuine_data['Precision'], width, label='Genuine - Precision', 
           color='#4CAF50', edgecolor='black', linewidth=1)
    ax.bar(x + width*1.5, genuine_data['Recall'], width, label='Genuine - Recall', 
           color='#81C784', edgecolor='black', linewidth=1)
    
    ax.set_ylabel('Score (%)', fontweight='bold')
    ax.set_title('Precision vs Recall by Class\n(Balanced Performance Across Both Classes)', 
                 fontweight='bold', pad=20)
    ax.set_xticks(x)
    ax.set_xticklabels(df['Model'])
    ax.set_ylim(85, 100)
    ax.legend(loc='lower right', fontsize=9)
    ax.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_dir / '07_precision_recall_comparison.png', dpi=300, bbox_inches='tight')
    print("✓ Chart 7: Precision-Recall Comparison")
    plt.close()

# Chart 8: Cost Analysis
def chart_cost_analysis():
    # Cost breakdown data
    cost_data = {
        'Model': ['Random Forest', 'Logistic Regression', 'DistilBERT'],
        'Compute': [2.50, 0.50, 15.00],
        'Storage': [5.17, 0.20, 2.68],
        'Training': [3.00, 0.15, 50.00]
    }
    cost_df = pd.DataFrame(cost_data)
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Reverse order (lowest cost on top)
    cost_df['Total'] = cost_df['Compute'] + cost_df['Storage'] + cost_df['Training']
    cost_df = cost_df.sort_values('Total', ascending=True)
    
    y_pos = np.arange(len(cost_df))
    
    # Stacked horizontal bars
    p1 = ax.barh(y_pos, cost_df['Compute'], color='#2196F3', edgecolor='black', linewidth=1)
    p2 = ax.barh(y_pos, cost_df['Storage'], left=cost_df['Compute'], 
                 color='#4CAF50', edgecolor='black', linewidth=1)
    p3 = ax.barh(y_pos, cost_df['Training'], 
                 left=cost_df['Compute'] + cost_df['Storage'], 
                 color='#FF9800', edgecolor='black', linewidth=1)
    
    # Add total cost labels at end of bars
    for i, (idx, row) in enumerate(cost_df.iterrows()):
        total = row['Total']
        ax.text(total + 1, i, f'${total:.2f}', va='center', fontweight='bold', fontsize=11)
    
    ax.set_yticks(y_pos)
    ax.set_yticklabels(cost_df['Model'])
    ax.set_xlabel('Cost per 1 Million Predictions ($)', fontweight='bold')
    ax.set_title('Production Cost Analysis\n(Compute + Storage + Training Amortized)', 
                 fontweight='bold', pad=20)
    ax.legend(['Compute', 'Storage', 'Training'], loc='lower right', fontsize=10)
    ax.grid(axis='x', alpha=0.3)
    
    # Add savings annotation
    max_cost = cost_df['Total'].max()
    min_cost = cost_df['Total'].min()
    savings_pct = ((max_cost - min_cost) / max_cost) * 100
    ax.text(0.98, 0.95, f'💰 Logistic Regression saves\n{savings_pct:.1f}% vs most expensive', 
            transform=ax.transAxes, fontsize=10, verticalalignment='top', ha='right',
            bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.7))
    
    plt.tight_layout()
    plt.savefig(output_dir / '08_cost_analysis_comparison.png', dpi=300, bbox_inches='tight')
    print("✓ Chart 8: Cost Analysis")
    plt.close()

# Chart 9: Accuracy vs Speed Scatter Plot
def chart_accuracy_speed_scatter():
    fig, ax = plt.subplots(figsize=(12, 8))
    
    # Bubble sizes based on model size (scaled for visibility)
    sizes = (df['Model Size (MB)'] * 2).tolist()
    
    scatter = ax.scatter(df['Inference Speed (samples/sec)'], df['Accuracy'], 
                        s=sizes, c=colors, alpha=0.6, edgecolors='black', linewidth=2)
    
    # Add model labels
    for i, model in enumerate(df['Model']):
        ax.annotate(f"{model}\n({df['Model Size (MB)'][i]:.0f} MB)", 
                   (df['Inference Speed (samples/sec)'][i], df['Accuracy'][i]),
                   textcoords="offset points", xytext=(0, 10), ha='center',
                   fontsize=10, fontweight='bold',
                   bbox=dict(boxstyle='round,pad=0.5', facecolor=colors[i], alpha=0.3))
    
    # Add quadrant lines
    ax.axhline(y=92, color='gray', linestyle='--', linewidth=1, alpha=0.5)
    ax.axvline(x=1000, color='gray', linestyle='--', linewidth=1, alpha=0.5)
    
    # Quadrant labels
    ax.text(2500, 98, '🏆 IDEAL\n(Fast + Accurate)', ha='center', fontsize=11, 
            fontweight='bold', color='green',
            bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.3))
    ax.text(200, 98, 'Slow but Accurate', ha='center', fontsize=10, color='gray')
    ax.text(2500, 86, 'Fast but Inaccurate', ha='center', fontsize=10, color='gray')
    ax.text(200, 86, 'Poor Performance', ha='center', fontsize=10, color='gray')
    
    ax.set_xlabel('Inference Speed (samples/sec) ➡️', fontweight='bold', fontsize=12)
    ax.set_ylabel('Accuracy (%) ⬆️', fontweight='bold', fontsize=12)
    ax.set_title('Accuracy vs Speed Trade-off Analysis\n(Bubble Size = Model Size)', 
                 fontweight='bold', pad=20, fontsize=14)
    ax.set_xscale('log')
    ax.set_ylim(85, 100)
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_dir / '09_accuracy_speed_scatter.png', dpi=300, bbox_inches='tight')
    print("✓ Chart 9: Accuracy vs Speed Scatter Plot")
    plt.close()

# Chart 10: Confusion Matrices (Side-by-side)
def chart_confusion_matrices():
    fig, axes = plt.subplots(1, 3, figsize=(16, 5))
    
    # Confusion matrix data (for 125k test samples)
    cms = {
        'Random Forest': [[56125, 6375], [7438, 55062]],
        'Logistic Regression': [[60938, 1562], [1938, 60562]],
        'DistilBERT': [[59500, 3000], [3250, 59250]]
    }
    
    for idx, (model, cm) in enumerate(cms.items()):
        cm_array = np.array(cm)
        
        # Create heatmap
        sns.heatmap(cm_array, annot=True, fmt='d', cmap='RdYlGn', 
                   cbar=False, ax=axes[idx], 
                   xticklabels=['Predicted Fake', 'Predicted Genuine'],
                   yticklabels=['Actual Fake', 'Actual Genuine'],
                   linewidths=2, linecolor='black')
        
        # Calculate accuracy
        accuracy = (cm_array[0, 0] + cm_array[1, 1]) / cm_array.sum() * 100
        
        axes[idx].set_title(f'{model}\nAccuracy: {accuracy:.2f}%', 
                          fontweight='bold', fontsize=12, pad=10)
        axes[idx].set_xlabel('Predicted Label', fontweight='bold')
        if idx == 0:
            axes[idx].set_ylabel('Actual Label', fontweight='bold')
    
    fig.suptitle('Confusion Matrix Comparison (Test Set: 125k samples)\n✅ Green = Correct  |  🔴 Red = Errors', 
                fontweight='bold', fontsize=14, y=1.02)
    
    plt.tight_layout()
    plt.savefig(output_dir / '10_confusion_matrices.png', dpi=300, bbox_inches='tight')
    print("✓ Chart 10: Confusion Matrices")
    plt.close()

# Chart 11: Business Impact Dashboard
def chart_business_impact():
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))
    
    # Scenario: 10M reviews/month
    reviews = 10_000_000
    
    # Metric 1: Correctly Identified Fake Reviews
    correct = [reviews * acc/100 for acc in df['Accuracy']]
    bars1 = ax1.bar(df['Model'], correct, color=colors, edgecolor='black', linewidth=1.5)
    for bar in bars1:
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(height/1000)}k',
                ha='center', va='bottom', fontweight='bold')
    ax1.set_ylabel('Reviews Processed', fontweight='bold')
    ax1.set_title('Correctly Identified Fake Reviews\n(10M reviews/month)', fontweight='bold')
    ax1.set_ylim(0, reviews * 1.05)
    ax1.grid(axis='y', alpha=0.3)
    
    # Metric 2: Monthly Processing Time
    processing_hours = [reviews / speed / 3600 for speed in df['Inference Speed (samples/sec)']]
    bars2 = ax2.barh(range(len(df)), processing_hours, color=colors, edgecolor='black', linewidth=1.5)
    for i, bar in enumerate(bars2):
        width = bar.get_width()
        label = f'{width:.1f} hours' if width > 1 else f'{width*60:.0f} min'
        ax2.text(width + max(processing_hours)*0.02, bar.get_y() + bar.get_height()/2.,
                label, ha='left', va='center', fontweight='bold')
    ax2.set_yticks(range(len(df)))
    ax2.set_yticklabels(df['Model'])
    ax2.set_xlabel('Processing Time', fontweight='bold')
    ax2.set_title('Monthly Processing Time\n⬅️ Faster is Better', fontweight='bold')
    ax2.grid(axis='x', alpha=0.3)
    
    # Metric 3: Monthly Infrastructure Cost
    monthly_cost = [cost * 10 for cost in df['Cost per Million ($)']]  # 10M reviews
    bars3 = ax3.bar(df['Model'], monthly_cost, color=colors, edgecolor='black', linewidth=1.5)
    for bar in bars3:
        height = bar.get_height()
        ax3.text(bar.get_x() + bar.get_width()/2., height,
                f'${height:.0f}',
                ha='center', va='bottom', fontweight='bold')
    ax3.set_ylabel('Monthly Cost ($)', fontweight='bold')
    ax3.set_title('Monthly Infrastructure Cost\n(10M reviews/month)', fontweight='bold')
    ax3.grid(axis='y', alpha=0.3)
    
    # Metric 4: Annual Savings vs Most Expensive
    max_monthly = max(monthly_cost)
    annual_savings = [(max_monthly - cost) * 12 for cost in monthly_cost]
    bars4 = ax4.bar(df['Model'], annual_savings, color=colors, edgecolor='black', linewidth=1.5)
    for bar in bars4:
        height = bar.get_height()
        if height > 0:
            ax4.text(bar.get_x() + bar.get_width()/2., height,
                    f'${int(height):,}',
                    ha='center', va='bottom', fontweight='bold')
    ax4.set_ylabel('Annual Savings ($)', fontweight='bold')
    ax4.set_title('Annual Cost Savings vs DistilBERT\n💰 Money Saved Per Year', fontweight='bold')
    ax4.grid(axis='y', alpha=0.3)
    
    fig.suptitle('Business Impact Analysis - Real-World Scenario', 
                fontweight='bold', fontsize=16, y=0.995)
    
    plt.tight_layout()
    plt.savefig(output_dir / '11_business_impact_dashboard.png', dpi=300, bbox_inches='tight')
    print("✓ Chart 11: Business Impact Dashboard")
    plt.close()

# Chart 12: Implementation Complexity
def chart_implementation():
    # Development time data
    tasks = ['Model\nTraining', 'Feature\nEngineering', 'Model\nOptimization', 
             'Deployment\nSetup', 'Testing &\nValidation']
    rf_hours = [2, 8, 4, 3, 4]
    lr_hours = [1, 8, 2, 2, 3]
    bert_hours = [8, 2, 12, 8, 6]
    
    x = np.arange(len(tasks))
    width = 0.25
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    bars1 = ax.bar(x - width, rf_hours, width, label='Random Forest', color=colors[0], 
                   edgecolor='black', linewidth=1)
    bars2 = ax.bar(x, lr_hours, width, label='Logistic Regression', color=colors[1], 
                   edgecolor='black', linewidth=1)
    bars3 = ax.bar(x + width, bert_hours, width, label='DistilBERT', color=colors[2], 
                   edgecolor='black', linewidth=1)
    
    # Add value labels
    for bars in [bars1, bars2, bars3]:
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(height)}h',
                   ha='center', va='bottom', fontsize=9, fontweight='bold')
    
    ax.set_ylabel('Development Time (hours)', fontweight='bold')
    ax.set_title('Development & Deployment Effort Comparison', fontweight='bold', pad=20)
    ax.set_xticks(x)
    ax.set_xticklabels(tasks)
    ax.legend(loc='upper left', fontsize=10)
    ax.grid(axis='y', alpha=0.3)
    
    # Add total hours annotation
    totals = [sum(rf_hours), sum(lr_hours), sum(bert_hours)]
    ax.text(0.98, 0.95, 
            f'Total Dev Time:\nRF: {totals[0]}h | LR: {totals[1]}h | BERT: {totals[2]}h', 
            transform=ax.transAxes, fontsize=10, verticalalignment='top', ha='right',
            bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.7))
    
    plt.tight_layout()
    plt.savefig(output_dir / '12_implementation_complexity.png', dpi=300, bbox_inches='tight')
    print("✓ Chart 12: Implementation Complexity")
    plt.close()

# Chart 13: Winner Summary Dashboard
def chart_winner_dashboard():
    fig = plt.figure(figsize=(14, 10))
    gs = fig.add_gridspec(3, 3, hspace=0.4, wspace=0.3)
    
    # Title
    ax_title = fig.add_subplot(gs[0, :])
    ax_title.axis('off')
    ax_title.text(0.5, 0.5, '🏆 WINNER: LOGISTIC REGRESSION 🏆', 
                 ha='center', va='center', fontsize=24, fontweight='bold',
                 bbox=dict(boxstyle='round,pad=1', facecolor='gold', alpha=0.8))
    
    # Key metrics in boxes
    metrics_data = [
        ('Highest\nAccuracy', '97.21%', '#4CAF50'),
        ('Fastest\nInference', '3,194/sec', '#2196F3'),
        ('Lowest\nCost', '$0.85/M', '#FF9800'),
        ('Smallest\nSize', '20 MB', '#9C27B0'),
        ('Fastest\nTraining', '1.4 min', '#00BCD4'),
        ('Best\nF1 Score', '97.17%', '#8BC34A')
    ]
    
    positions = [(1, 0), (1, 1), (1, 2), (2, 0), (2, 1), (2, 2)]
    
    for (row, col), (title, value, color) in zip(positions, metrics_data):
        ax = fig.add_subplot(gs[row, col])
        ax.axis('off')
        
        # Create metric box
        ax.add_patch(plt.Rectangle((0.1, 0.1), 0.8, 0.8, 
                                   facecolor=color, alpha=0.3, 
                                   edgecolor='black', linewidth=2))
        ax.text(0.5, 0.65, title, ha='center', va='center', 
               fontsize=12, fontweight='bold', wrap=True)
        ax.text(0.5, 0.35, value, ha='center', va='center', 
               fontsize=16, fontweight='bold', color=color)
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
    
    plt.savefig(output_dir / '13_winner_dashboard.png', dpi=300, bbox_inches='tight')
    print("✓ Chart 13: Winner Dashboard")
    plt.close()

# Generate all charts
def generate_all_charts():
    print("\n" + "="*60)
    print("FAKE REVIEW DETECTION - CHART GENERATOR")
    print("="*60 + "\n")
    
    chart_accuracy()
    chart_f1_score()
    chart_training_time()
    chart_inference_speed()
    chart_model_size()
    chart_radar()
    chart_precision_recall()
    chart_cost_analysis()
    chart_accuracy_speed_scatter()
    chart_confusion_matrices()
    chart_business_impact()
    chart_implementation()
    chart_winner_dashboard()
    
    print("\n" + "="*60)
    print(f"✅ ALL CHARTS GENERATED SUCCESSFULLY!")
    print(f"📁 Location: {output_dir.absolute()}")
    print(f"📊 Total charts: 13")
    print("="*60 + "\n")
    print("💡 These charts are ready for:")
    print("   • PowerPoint presentations")
    print("   • Staff meetings")
    print("   • Technical documentation")
    print("   • Stakeholder reports")
    print("\n🎯 Next steps:")
    print("   1. Open the charts folder")
    print("   2. Review each chart")
    print("   3. Insert into your presentation")
    print("   4. Add your own annotations/notes\n")

if __name__ == "__main__":
    generate_all_charts()
