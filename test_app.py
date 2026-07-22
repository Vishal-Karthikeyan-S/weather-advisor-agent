import unittest
from app import get_coordinates, get_weather_forecast

class TestWeatherAdvisor(unittest.TestCase):
    def test_get_coordinates_valid_city(self):
        """Test that geocoding works for a valid city like London."""
        coords = get_coordinates("London")
        self.assertIsNotNone(coords)
        self.assertIn("lat", coords)
        self.assertIn("lon", coords)
        self.assertIn("name", coords)
        self.assertIn("country", coords)
        self.assertEqual(coords["name"], "London")

    def test_get_coordinates_invalid_city(self):
        """Test that geocoding returns None for a non-existent city."""
        coords = get_coordinates("ThisCityDefinitelyDoesNotExist12345")
        self.assertIsNone(coords)

    def test_get_weather_forecast(self):
        """Test that the weather forecast retrieves exactly 6 days of data with correct keys."""
        coords = get_coordinates("Paris")
        self.assertIsNotNone(coords)
        
        forecast = get_weather_forecast(coords["lat"], coords["lon"])
        self.assertIsNotNone(forecast)
        self.assertEqual(len(forecast), 6)
        
        required_keys = {
            "date", "day_name", "weather_code", "description", 
            "emoji", "temp_max", "temp_min", "precipitation", "windspeed"
        }
        
        for day in forecast:
            for key in required_keys:
                self.assertIn(key, day)
            self.assertIsInstance(day["temp_max"], (int, float))
            self.assertIsInstance(day["temp_min"], (int, float))
            self.assertIsInstance(day["precipitation"], (int, float))
            self.assertIsInstance(day["windspeed"], (int, float))

if __name__ == "__main__":
    unittest.main()
