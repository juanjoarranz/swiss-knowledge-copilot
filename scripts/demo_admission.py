"""Control new paid admissions only. Uses the operator's Azure CLI login."""

import argparse
import hashlib
import json
import re
import sys
from datetime import UTC, datetime

from azure.core import MatchConditions
from azure.core.exceptions import AzureError, ResourceModifiedError
from azure.data.tables import TableClient, UpdateMode
from azure.identity import AzureCliCredential

from backend.app.admission_store import AdmissionUnavailable, TableAdmissionStore


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("action", choices=("status", "suspend", "resume"))
    parser.add_argument(
        "--confirm",
        help="Confirmation from the latest status for this target and action",
    )
    parser.add_argument("--account", required=True, help="DEMO_STORAGE_ACCOUNT")
    parser.add_argument("--table", required=True, help="DEMO_ADMISSION_TABLE")
    args = parser.parse_args(argv)
    if (args.action == "status") != (args.confirm is None):
        parser.error("Use --confirm only for suspend and resume. Both require it.")
    if not re.fullmatch(r"[a-z0-9]{3,24}", args.account):
        parser.error("Expected a storage account name.")
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9]{2,62}", args.table):
        parser.error("Expected an Azure table name.")

    try:
        return _run(args)
    except ResourceModifiedError:
        print(
            "Concurrent change. Inspect status before deciding again.", file=sys.stderr
        )
    except (AzureError, AdmissionUnavailable):
        print(
            "Admission state unconfirmed. Verify access and status before retrying.",
            file=sys.stderr,
        )
    return 1


def _run(args: argparse.Namespace) -> int:
    target = f"{args.account}/{args.table}/demo/state"
    with (
        AzureCliCredential() as credential,
        TableClient(
            endpoint=f"https://{args.account}.table.core.windows.net",
            table_name=args.table,
            credential=credential,
            retry_total=0,
            connection_timeout=3.0,
            read_timeout=5.0,
        ) as table,
    ):
        store = TableAdmissionStore(
            table, partition_key="demo", clock=lambda: datetime.now(UTC)
        )
        usage, etag, suspended = store.read_state()
        action = "resume" if suspended else "suspend"
        confirmation = hashlib.sha256(f"{target}/{action}/{etag}".encode()).hexdigest()
        result = {
            "target": target,
            "suspended": suspended,
            "monthly_committed_micros": usage.monthly_committed_micros,
        }
        if args.action == "status":
            result.update(next_action=action, confirmation=confirmation)
        elif args.action != action or args.confirm != confirmation:
            print(
                "Target, action or state changed. Check status again.", file=sys.stderr
            )
            return 1
        else:
            table.update_entity(
                entity={
                    "PartitionKey": "demo",
                    "RowKey": "state",
                    "suspended": not suspended,
                },
                mode=UpdateMode.MERGE,
                etag=etag,
                match_condition=MatchConditions.IfNotModified,
            )
            current, _, flag = store.read_state()
            if flag == suspended:
                print("Change unconfirmed. Check status again.", file=sys.stderr)
                return 1
            result.update(
                suspended=flag,
                monthly_committed_micros=current.monthly_committed_micros,
            )
        print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
