import time
import requests

for attempt in range(3):

    try:
        r = requests.get("https://jsonplaceholder.typicode.com/todos/99999", timeout=5)
    except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as e: # not reached server/established connection at allll/ took to long
        print("attempt", attempt + 1, "network failure:", e)
        time.sleep(2 ** attempt)
        continue
    if r.status_code == 429 or r.status_code >= 500: # retry-able/temporary, server related errors, 429 = overload
        print("attempt", attempt + 1, "temporary:", r.status_code)
        time.sleep(2 ** attempt)
        continue
    print(r.status_code, r.json()) # code, json output yeh
    break

else: # python allows to attach else to a for
    print("gave up after 3 attempts")