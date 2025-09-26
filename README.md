
# Knowledge Graph: Crisis & Wellbeing

A knowledge graph project analyzing crisis and wellbeing data using Neo4j and Python.

## Setup

1. **Prerequisites**: Docker, Python 3.8+, Git, Make
2. **Clone and setup**:
   ```bash
   git clone <your-repo-url>
   cd kg-crisis-wellbeing
3. **Python Environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # Linux/macOS
   # venv\Scripts\activate   # Windows
   pip install -r requirements.txt
4. **Verify Installation**
   ```bash
   python --version
   docker --version
   docker compose version

Project Structure

data/ - Data storage (raw, processed, external)
scripts/etl/ - ETL pipeline scripts
notebooks/ - Jupyter notebooks for analysis
config/ - Configuration files
docs/ - Documentation

---

## 🔄 Complete Setup Commands

### All-in-One Setup Script
```bash
#!/bin/bash
# Complete setup script for kg-crisis-wellbeing project

echo "🚀 Setting up kg-crisis-wellbeing project..."

# 1. Create project structure
echo "📁 Creating project structure..."
mkdir -p kg-crisis-wellbeing/{data/{raw,processed,external},scripts/{etl,analysis},notebooks,config/{docker,neo4j},docs/{api,setup},tests}
cd kg-crisis-wellbeing

# 2. Initialize git
echo "📋 Initializing Git repository..."
git init

# 3. Create Python virtual environment
echo "🐍 Creating Python virtual environment..."
python3 -m venv venv
source venv/bin/activate

# 4. Install Python packages
echo "📦 Installing Python packages..."
pip install --upgrade pip
pip install pandas numpy matplotlib seaborn jupyter requests beautifulsoup4 lxml neo4j sqlalchemy psycopg2-binary scikit-learn nltk spacy pytest black flake8 ipykernel

# 5. Generate requirements.txt
echo "📝 Generating requirements.txt..."
pip freeze > requirements.txt

# 6. Create essential files
echo "📄 Creating essential files..."
touch docker-compose.yml Makefile

echo "✅ Setup complete!"
echo "📍 Project location: $(pwd)"
echo "🔧 Next steps:"
echo "   - Activate venv: source venv/bin/activate"
echo "   - Verify: python --version && pip list"
echo "   - Start coding in scripts/etl/ directory"