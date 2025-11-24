# test_orjson.py
import datetime
import orjson

now = datetime.datetime.now(datetime.timezone.utc)
data = {"timestamp": now, "message": "hello world"}

print(f"Original Python object: {data}")

try:
    # orjson.dumps returns bytes, so we decode it to a string to print
    json_output = orjson.dumps(data).decode()

    print("\nSuccess! orjson serialized the datetime object correctly.")
    print(f"JSON output: {json_output}")

except Exception as e:
    print(f"\nFailure! There was an error during serialization: {e}")