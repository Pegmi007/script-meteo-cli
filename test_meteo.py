import pytest
import meteo
from unittest.mock import patch, MagicMock

def test_ms_to_kmh():
    assert meteo.ms_to_kmh(10) == 36.0
    assert meteo.ms_to_kmh(0) == 0.0

def test_get_wind_direction():
    assert meteo.get_wind_direction(0) == "N"
    assert meteo.get_wind_direction(90) == "E"
    assert meteo.get_wind_direction(180) == "S"
    assert meteo.get_wind_direction(270) == "O"
    assert meteo.get_wind_direction(45) == "NE"
    assert meteo.get_wind_direction(360) == "N"

def test_get_wind_strength():
    assert meteo.get_wind_strength(0) == "calme"
    assert meteo.get_wind_strength(4) == "calme"
    assert meteo.get_wind_strength(15) == "légère brise"
    assert meteo.get_wind_strength(30) == "bonne brise"
    assert meteo.get_wind_strength(50) == "vent fort"
    assert meteo.get_wind_strength(80) == "tempête"
    assert meteo.get_wind_strength(100) == "ouragan"

def test_get_temp_color():
    assert meteo.get_temp_color(-5) == meteo.C.BLUE
    assert meteo.get_temp_color(8) == meteo.C.CYAN
    assert meteo.get_temp_color(15) == meteo.C.GREEN
    assert meteo.get_temp_color(25) == meteo.C.YELLOW
    assert meteo.get_temp_color(35) == meteo.C.RED

@patch('meteo.requests.get')
@patch('meteo.get_from_cache')
def test_fetch_weather_success(mock_cache, mock_get):
    mock_cache.return_value = None  # Force appel API
    
    # Prépare la fausse réponse de requests
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"name": "Paris", "main": {"temp": 18}}
    mock_get.return_value = mock_response

    data = meteo.fetch_weather("Paris", "fake_key")
    assert data["name"] == "Paris"
    assert data["main"]["temp"] == 18

@patch('meteo.requests.get')
@patch('meteo.get_from_cache')
def test_fetch_weather_errors(mock_cache, mock_get):
    mock_cache.return_value = None
    
    # Test Erreur 404 (Ville introuvable)
    mock_404 = MagicMock()
    mock_404.status_code = 404
    mock_get.return_value = mock_404

    with pytest.raises(LookupError, match="Ville introuvable"):
        meteo.fetch_weather("NullePart", "fake_key")
        
    # Test Erreur 401 (Problème de clé)
    mock_401 = MagicMock()
    mock_401.status_code = 401
    mock_get.return_value = mock_401

    with pytest.raises(PermissionError, match="Clé API invalide"):
        meteo.fetch_weather("Paris", "wrong_key")
