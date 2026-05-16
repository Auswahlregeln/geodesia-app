# 🌍 Geodesia: Comparación de Métricas en la Esfera

## Descripción
Aplicación para comparar métrica extrínseca vs intrínseca en la esfera terrestre.

## Requisitos
- Python 3.8+
- Streamlit, Numpy, Plotly

## Instalación
```bash
pip install -r requirements.txt

# Crear carpeta para el proyecto
mkdir -p ~/geodesia-app
cd ~/geodesia-app

# Copiar tu app.py a esta carpeta
cp ~/app.py .

# Crear archivo requirements.txt (lista de dependencias)
cat > requirements.txt << 'EOF'
streamlit>=1.28.0
numpy>=1.24.0
plotly>=5.17.0
