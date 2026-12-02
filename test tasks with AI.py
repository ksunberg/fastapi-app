import pandas as pd


def dict_to_dataframe(data: dict) -> pd.DataFrame:
    """Превращает словарь с вложенными словарями в DataFrame.

    Вложенные ключи соединяются через "__", например:
    {"pricing": {"rate": {"amount": 100}}} -> "pricing__rate__amount".
    Списки остаются значением ячейки без изменений.
    """
    return pd.json_normalize(data, sep="__")


if __name__ == "__main__":
    sample = {
        "url": "https://www.airbnb.com/rooms/37674309",
        "name": "Full Room with 1 Bed, Hotel Fusion",
        "numberOfGuests": 2,
        "address": "San Francisco, California, US",
        "roomType": "Room in boutique hotel",
        "location": {"lat": 37.78683, "lng": -122.40929},
        "reviews": ["Wonderfull!", "It was great"],
        "pricing": {
            "rate": {
                "amount": 10000,
                "amount_formatted": "$10,000",
                "currency": "USD",
                "is_micros_accuracy": False,
            },
            "rate_type": "nightly",
            "rate_with_fee": {
                "amount": 10000,
                "amount_formatted": "$10,000",
                "currency": "USD",
                "is_micros_accuracy": False,
            },
        },
    }

    df = dict_to_dataframe(sample)
    print(df.to_dict(orient="records")[0])
