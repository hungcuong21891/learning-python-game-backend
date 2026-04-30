from temperature import temperature_celsius_to_fahrenheit


def test_temperature_celsius_to_fahrenheit_100():
    assert temperature_celsius_to_fahrenheit(100) == 212


def test_temperature_celsius_to_fahrenheit_0():
    assert temperature_celsius_to_fahrenheit(0) == 32


def test_temperature_celsius_to_fahrenheit_minus_40():
    assert temperature_celsius_to_fahrenheit(-40) == -40
