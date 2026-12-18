"""L6 Verification: inspect actual output, reject, revise."""
def verify(task, checks):
    passed=[k for k,v in checks.items() if v]
    failed=[k for k,v in checks.items() if not v]
    return {"task":task,"status":"PASSED" if not failed else "PARTIALLY PASSED",
            "passed":passed,"failed":failed,
            "revision":"adjust failed, preserve passed" if failed else None}
