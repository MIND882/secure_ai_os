package execution

default decision := {
  "result": "deny",
  "reason": "No matching policy"
}

# ------------------------------------------------
# HARD DENY RULES (never allowed)
# ------------------------------------------------
deny[msg] if {
  input.action.type == "delete_db"
  msg := "Action denied by policy"
}

# ------------------------------------------------
# REQUIRE HUMAN APPROVAL
# ------------------------------------------------
require_approval[msg] if {
  input.action.type == "transfer_money"
  input.project.plan != "enterprise"
  msg := "Human approval required"
}

# ------------------------------------------------
# ALLOW RULES
# ------------------------------------------------
allow if {
  input.action.type == "read_data"
}

allow if {
  input.action.type == "infer"
}

# ------------------------------------------------
# FINAL DECISION OBJECT
# ------------------------------------------------
decision := {
  "result": "deny",
  "reason": deny[_]
} if deny[_]

decision := {
  "result": "require_approval",
  "reason": require_approval[_]
} if require_approval[_]

decision := {
  "result": "allow",
  "reason": "Allowed by policy"
} if allow
