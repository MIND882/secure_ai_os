import json
import subprocess
import uuid


class SandboxError(Exception):
    pass


def run_in_sandbox(action_type: str, payload: dict) -> dict:
    """
    Runs allowed action inside Docker sandbox.
    FAIL-CLOSED by design.
    """

    container_name = f"sandbox-{uuid.uuid4().hex[:8]}"

    try:
        process = subprocess.run(
            [
                "docker", "run", "--rm",
                "-i",   
                "--name", container_name,

                # 🔒 HARD SECURITY LIMITS
                "--memory", "128m",
                "--cpus", "0.5",
                "--network", "none",

                "secure-ai-sandbox:latest",
            ],
            input=json.dumps({
                "action_type": action_type,
                "payload": payload,
            }).encode(),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=5,  # ⏱️ hard execution limit
        )

        if process.returncode != 0:
            raise SandboxError(process.stderr.decode())

        return json.loads(process.stdout.decode())

    except subprocess.TimeoutExpired:
        raise SandboxError("Sandbox execution timed out")

    except Exception as exc:
        print("SANDBOX ERROR:", exc)
        raise SandboxError(str(exc))
