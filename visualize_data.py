import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Load the data
base_dir = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(base_dir, "Capgemini  Infra-All Incidents Opened Today 2025.xlsx")
df = pd.read_excel(file_path, sheet_name="Page 1")

# Convert datetime columns
date_cols = ["Opened", "Created", "Resolve Time"]
for col in date_cols:
    if col in df.columns:
        df[col] = pd.to_datetime(df[col], errors="coerce")

# Set style
plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette("husl")

# Create figure with subplots
fig = plt.figure(figsize=(16, 14))

# 1. Incident State Distribution (Pie Chart)
ax1 = fig.add_subplot(2, 3, 1)
state_counts = df['State'].value_counts()
colors = ['#2ecc71', '#3498db', '#f39c12', '#e74c3c']
ax1.pie(state_counts.values, labels=state_counts.index, autopct='%1.1f%%',
        colors=colors[:len(state_counts)], startangle=90)
ax1.set_title('Incident State Distribution', fontsize=12, fontweight='bold')

# 2. Priority Distribution (Bar Chart)
ax2 = fig.add_subplot(2, 3, 2)
priority_counts = df['Priority'].value_counts().sort_index()
bars = ax2.bar(priority_counts.index, priority_counts.values, color=['#e74c3c', '#f39c12', '#3498db'])
ax2.set_title('Incidents by Priority', fontsize=12, fontweight='bold')
ax2.set_xlabel('Priority')
ax2.set_ylabel('Count')
ax2.tick_params(axis='x', rotation=15)
for bar, val in zip(bars, priority_counts.values):
    ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.2, str(val),
             ha='center', fontweight='bold')

# 3. Assignment Group Distribution (Horizontal Bar)
ax3 = fig.add_subplot(2, 3, 3)
group_counts = df['Assignment Group'].value_counts()
colors_bar = sns.color_palette("viridis", len(group_counts))
bars = ax3.barh(group_counts.index, group_counts.values, color=colors_bar)
ax3.set_title('Incidents by Assignment Group', fontsize=12, fontweight='bold')
ax3.set_xlabel('Count')
for bar, val in zip(bars, group_counts.values):
    ax3.text(val + 0.1, bar.get_y() + bar.get_height()/2, str(val), va='center')

# 4. Environment Distribution (Donut Chart)
ax4 = fig.add_subplot(2, 3, 4)
env_counts = df['Environment or Landscape'].value_counts()
wedges, texts, autotexts = ax4.pie(env_counts.values, labels=env_counts.index,
                                    autopct='%1.1f%%', colors=['#9b59b6', '#1abc9c'],
                                    wedgeprops=dict(width=0.6))
ax4.set_title('Production vs QA Environment', fontsize=12, fontweight='bold')

# 5. Source/Bottler Impact (Bar Chart)
ax5 = fig.add_subplot(2, 3, 5)
source_counts = df['Source or Bottler impacted'].value_counts()
bars = ax5.bar(range(len(source_counts)), source_counts.values, color='#3498db')
ax5.set_xticks(range(len(source_counts)))
ax5.set_xticklabels([s[:20] + '...' if len(s) > 20 else s for s in source_counts.index],
                     rotation=45, ha='right')
ax5.set_title('Source/Bottler Impact', fontsize=12, fontweight='bold')
ax5.set_ylabel('Count')
for bar, val in zip(bars, source_counts.values):
    ax5.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.2, str(val),
             ha='center', fontweight='bold')

# 6. Incidents Timeline (by Hour)
ax6 = fig.add_subplot(2, 3, 6)
df['Hour'] = df['Opened'].dt.hour
hourly_counts = df.groupby('Hour').size()
ax6.plot(hourly_counts.index, hourly_counts.values, marker='o', linewidth=2,
         markersize=8, color='#e74c3c')
ax6.fill_between(hourly_counts.index, hourly_counts.values, alpha=0.3, color='#e74c3c')
ax6.set_title('Incidents by Hour of Day', fontsize=12, fontweight='bold')
ax6.set_xlabel('Hour')
ax6.set_ylabel('Number of Incidents')
ax6.set_xticks(hourly_counts.index)

plt.tight_layout()
plt.savefig(os.path.join(base_dir, 'incident_analysis_1.png'), dpi=150, bbox_inches='tight')
plt.show()

# Second figure for more detailed analysis
fig2 = plt.figure(figsize=(14, 10))

# 7. Top 10 Assignees
ax7 = fig2.add_subplot(2, 2, 1)
assignee_counts = df['Assigned To'].value_counts().head(10)
colors_assignee = sns.color_palette("coolwarm", len(assignee_counts))
bars = ax7.barh([name.split('(')[0].strip()[:20] for name in assignee_counts.index],
                 assignee_counts.values, color=colors_assignee)
ax7.set_title('Top 10 Assignees by Incident Count', fontsize=12, fontweight='bold')
ax7.set_xlabel('Number of Incidents')
for bar, val in zip(bars, assignee_counts.values):
    ax7.text(val + 0.05, bar.get_y() + bar.get_height()/2, str(val), va='center')

# 8. Priority vs State Heatmap
ax8 = fig2.add_subplot(2, 2, 2)
pivot_table = pd.crosstab(df['Priority'], df['State'])
sns.heatmap(pivot_table, annot=True, fmt='d', cmap='YlOrRd', ax=ax8, cbar_kws={'label': 'Count'})
ax8.set_title('Priority vs State Heatmap', fontsize=12, fontweight='bold')

# 9. Assignment Group vs Priority Stacked Bar
ax9 = fig2.add_subplot(2, 2, 3)
group_priority = pd.crosstab(df['Assignment Group'], df['Priority'])
group_priority.plot(kind='barh', stacked=True, ax=ax9, colormap='RdYlGn_r')
ax9.set_title('Assignment Group by Priority', fontsize=12, fontweight='bold')
ax9.set_xlabel('Number of Incidents')
ax9.legend(title='Priority', bbox_to_anchor=(1.02, 1), loc='upper left')

# 10. State by Environment
ax10 = fig2.add_subplot(2, 2, 4)
env_state = pd.crosstab(df['State'], df['Environment or Landscape'])
env_state.plot(kind='bar', ax=ax10, color=['#9b59b6', '#1abc9c'])
ax10.set_title('Incident State by Environment', fontsize=12, fontweight='bold')
ax10.set_xlabel('State')
ax10.set_ylabel('Count')
ax10.tick_params(axis='x', rotation=45)
ax10.legend(title='Environment')

plt.tight_layout()
plt.savefig(os.path.join(base_dir, 'incident_analysis_2.png'), dpi=150, bbox_inches='tight')
plt.show()

print("\nVisualizations saved as:")
print(f"  - {os.path.join(base_dir, 'incident_analysis_1.png')}")
print(f"  - {os.path.join(base_dir, 'incident_analysis_2.png')}")
