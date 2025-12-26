import json
import sys
import time

def main():
    """
    Receives JSON via STDIN
    Returns JSON via STDOUT
    """

    raw_input = sys.stdin.read()
    data = json.loads(raw_input)

    action = data.get("action_type")
    payload = data.get("payload", {})

    # 🔐 Controlled execution (V1)
    if action == "read_data":
        result = {
            "data": "sample data from sandbox"
        }

    elif action == "infer":
        result = {
            "prediction": "class_A"
        }

    else:
        result = {
            "error": "Unsupported action"
        }

    # simulate work
    time.sleep(0.3)

    print(json.dumps({
        "status": "ok",
        "result": result
    }))


if __name__ == "__main__":
    main()
