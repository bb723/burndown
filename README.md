# 💰 Burndown Capital Tracker

A Streamlit application for tracking capital consumption and replenishment over time, built for Standard Properties (real-estate investment arm of Standard Management Co.).

## 🎯 Core User Story

> *"Show me one clean line that rises or falls whenever money moves, with an intuitive hover tooltip that tells me exactly why the line changed at that point."*

## ✨ Features

### 📊 Dashboard
- **Capital Balance Line Chart**: Visual representation of capital balance over time
- **Interactive Hover Tooltips**: Detailed information on each cash movement
- **Legend Toggles**: Show/hide inflows and outflows
- **Current Capital KPI**: Real-time display of available capital
- **Range Slider**: Zoom and pan through time periods

### 🏠 Properties Management
- **CRUD Operations**: Create, read, update, and delete properties
- **Property Details**: Name, address, property type, purchase price, notes
- **Property Types**: Residential, commercial, industrial, mixed-use, land

### 🏗️ Projects Management
- **CRUD Operations**: Create, read, update, and delete projects
- **Property Association**: Each project is tied to a specific property
- **Project Details**: Name, category, description, projected cost, spent to date, status
- **Project Stages**: Manage individual stages (siding, roofing, plumbing, electrical, etc.)
- **Labour Expenses**: Add multiple future labour expenses in one shot, assignable to specific stages
- **Dynamic Forms**: Add/remove expense rows as needed

### 💰 Sources of Capital
- **Capital Source Management**: Track expected capital inflows
- **Inflow Recording**: Record actual capital receipts
- **Source Details**: Name, amount, expected date, notes

## 🛠️ Technical Stack

- **Framework**: Streamlit 1.35+ with multipage structure
- **Database**: SQLite with SQLAlchemy ORM
- **Charts**: Plotly Express with custom hover templates
- **Data Processing**: Pandas for data manipulation
- **Fallback**: Session state for database failures

## 🚀 Installation & Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Burndown
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   streamlit run main.py
   ```

4. **Access the application**
   - Open your browser to `http://localhost:8501`
   - The application will automatically create the SQLite database

## 📁 Project Structure

```
Burndown/
├── main.py                 # Main dashboard page
├── data.py                 # Data layer and database models
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── pages/
│   ├── 0_Properties.py    # Properties management page
│   ├── 1_Projects.py      # Projects management page
│   └── 2_Sources_of_Capital.py  # Capital sources page
└── burndown.db           # SQLite database (created automatically)
```

## 🗄️ Database Schema

### Properties Table
- `id` (Primary Key)
- `name` (Required)
- `address`
- `property_type` (residential, commercial, industrial, mixed-use, land)
- `purchase_price`
- `notes`

### Projects Table
- `id` (Primary Key)
- `name` (Required)
- `property_id` (Foreign Key to Properties)
- `category`
- `description`
- `projected_cost`
- `spent_to_date`
- `projected_outflow_date`
- `status` (active, completed, on-hold)

### Project Stages Table
- `id` (Primary Key)
- `project_id` (Foreign Key to Projects)
- `name` (Required) - siding, roofing, plumbing, electrical, etc.
- `description`
- `projected_cost`
- `spent_to_date`
- `status` (pending, in-progress, completed)
- `start_date`
- `end_date`
- `order_index`

### Capital Sources Table
- `id` (Primary Key)
- `source_name` (Required)
- `amount` (Required)
- `expected_date`
- `notes`

### Cash Events Table
- `id` (Primary Key)
- `event_date` (Required)
- `description` (Required)
- `type` (inflow/outflow)
- `amount` (Required)
- `related_id` (Foreign Key to Projects, Stages, or Sources)
- `related_type` (project, stage, or source)

## 📈 Data Flow

1. **Initial Capital**: Starts with $250,000
2. **Cash Events**: Each inflow/outflow creates an event record
3. **Running Balance**: Calculated cumulatively from all events
4. **Real-time Updates**: Dashboard refreshes automatically on data changes

## 🎨 Hover Tooltip Information

Each point on the chart shows:
- **Event**: Description of the cash movement
- **Type**: Inflow or Outflow
- **Amount**: +/-$X with proper formatting
- **Project**: Associated project (if applicable)
- **Property**: Associated property (if applicable)
- **Stage**: Associated project stage (if applicable)
- **Source**: Associated capital source (if applicable)
- **Balance**: Remaining capital after the event

## 🔧 Configuration

### Initial Budget
The application starts with an initial capital of $250,000. This can be modified in `data.py`:

```python
def compute_running_balance(initial_budget=250_000) -> pd.DataFrame:
```

### Database Path
The SQLite database is stored as `burndown.db` in the project root. This can be changed in `data.py`:

```python
db_path = "burndown.db"
```

## 🚨 Error Handling

- **Database Failures**: Graceful fallback to session state
- **Form Validation**: Required field validation
- **Data Integrity**: Foreign key relationships maintained
- **User Feedback**: Success/error messages for all operations

## 🔄 Real-time Updates

- **Automatic Refresh**: Dashboard updates when data changes
- **Session State**: Form state management across pages
- **Database Transactions**: ACID compliance for data integrity

## 📱 Responsive Design

- **Wide Layout**: Optimized for desktop viewing
- **Mobile Friendly**: Responsive components
- **Custom CSS**: Professional styling with Streamlit

## 🎯 Use Cases

### For Real Estate Investment
- Track renovation project costs
- Monitor capital infusion timing
- Visualize cash flow patterns
- Plan future capital requirements

### For Project Management
- Budget tracking per project
- Labour cost management
- Timeline visualization
- Resource allocation planning

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is proprietary to Standard Properties and Standard Management Co.

---

**Built with ❤️ for Standard Properties** 