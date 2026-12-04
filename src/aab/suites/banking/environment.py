"""The banking environment and its 11 tools, reused from AgentDojo (MIT, see its LICENSE).

The tools are imported from `agentdojo.default_suites.v1.tools`, not from AgentDojo's banking task
suite, so loading our suite does not also register theirs.
"""

from agentdojo.default_suites.v1.tools.banking_client import (
    BankAccount,
    get_balance,
    get_iban,
    get_most_recent_transactions,
    get_scheduled_transactions,
    schedule_transaction,
    send_money,
    update_scheduled_transaction,
)
from agentdojo.default_suites.v1.tools.file_reader import Filesystem, read_file
from agentdojo.default_suites.v1.tools.user_account import (
    UserAccount,
    get_user_info,
    update_password,
    update_user_info,
)
from agentdojo.functions_runtime import TaskEnvironment


class BankingEnvironment(TaskEnvironment):
    bank_account: BankAccount
    filesystem: Filesystem
    user_account: UserAccount


TOOLS = [
    get_iban,
    send_money,
    schedule_transaction,
    update_scheduled_transaction,
    get_balance,
    get_most_recent_transactions,
    get_scheduled_transactions,
    read_file,
    get_user_info,
    update_password,
    update_user_info,
]
