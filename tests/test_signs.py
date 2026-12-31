import pytest

from app.signs import SIGNS, find_signs, is_mostly_english_letters, overall_level


def ids(message):
    return {s["id"] for s in find_signs(message)}


@pytest.mark.parametrize("sign, message", [
    ("pay_fee", "Please pay the visa fee of AED 500 today."),
    ("pay_fee", "Registration fee: AED 300"),
    ("pay_fee", "There is no fee, only a refundable deposit of AED 300."),
    ("pay_fee", "Pay the visa fee and it will be reimbursed by the company."),
    ("pay_fee", "If you do not pay the visa fee, you will lose the job."),
    ("pay_fee", "You do not need experience, just pay the training charges."),
    ("pay_fee", "The company asks you to pay a processing fee."),
    ("bank_details", "Send your passport, photo and bank details."),
    ("bank_details", "Kindly share your IBAN with me"),
    ("open_account", "You must open a bank account in your name."),
    ("move_money", "You will receive money from clients and transfer it to our partner."),
    ("move_money", "Collect payments through your personal account."),
    ("secret_code", "Tell me the OTP you received."),
    ("visit_visa_work", "You can start working on a visit visa from Sunday."),
    ("chat_only", "Contact us on WhatsApp only."),
    ("chat_only", "Send your CV on WhatsApp 050 000 0000"),
    ("instant_job", "No interview needed!"),
    ("instant_job", "100% guaranteed visa"),
    ("easy_money", "Earn AED 700 per day from home"),
    ("identity_papers", "Send a copy of your passport"),
    ("free_email", "Email your CV to hr.jobs@gmail.com"),
    ("pressure", "Reply within 2 hours"),
    ("link_short", "Apply here: bit.ly/abc123"),
    ("link_disguised", "Check your offer at https://mohre-offers.example/check"),
    ("link_disguised", "http://jobs.example@203.0.113.5/apply"),
])
def test_finds_sign(sign, message):
    assert sign in ids(message)


@pytest.mark.parametrize("message", [
    "We never ask candidates to pay any fee.",
    "Do not share your bank details or OTP with anyone.",
    "Visa fees are paid by the company.",
    "The company will pay visa fees and medical costs.",
    "Beware of anyone asking you to pay a fee.",
    "Pay: AED 5,000 per month plus housing.",
    "We pay AED 5,000 per month.",
    "After joining, provide your bank details to payroll for your salary.",
    "Candidates on a visit visa can apply.",
    "You will receive your salary in your bank account.",
    "Process payments and send invoices to clients.",
    "We will reply within 24 hours.",
    "Immediate joining preferred.",
    "Check your offer at https://www.mohre.gov.ae/en",
    "Email careers@company.example or message us on WhatsApp.",
])
def test_leaves_normal_words_alone(message):
    assert ids(message) == set()


def test_invisible_letters_and_bold_text_do_not_hide_a_sign():
    assert "pay_fee" in ids("pay the vi\u200bsa f\u200bee")
    assert "pay_fee" in ids("𝗽𝗮𝘆 𝘁𝗵𝗲 𝘃𝗶𝘀𝗮 𝗳𝗲𝗲")


def test_quotes_point_at_the_original_words():
    message = "🎉 Hello! Please pay the vi\u200bsa fee now"
    quote = find_signs(message)[0]["quotes"][0]
    assert message[quote["start"]:quote["end"]] == quote["text"] == "pay the vi\u200bsa fee"


def test_a_sentence_can_continue_on_the_next_line():
    assert "bank_details" in ids("Please send your bank\ndetails today")


def test_most_serious_sign_comes_first_and_decides_the_level():
    signs = find_signs("Hurry! Send your passport copy and pay the visa fee.")
    assert [s["level"] for s in signs] == ["high", "medium", "low"]
    assert overall_level(signs) == "high"
    assert overall_level([]) == "none"


def test_other_scripts_are_reported_as_not_readable():
    assert is_mostly_english_letters("Pay the fee")
    assert not is_mostly_english_letters("वीज़ा के लिए पैसे भेजें")
    assert not is_mostly_english_letters("وظيفة في دبي")


def test_long_message_is_checked_quickly():
    import time
    start = time.perf_counter()
    find_signs("send pay receive money open no work " * 280)
    assert time.perf_counter() - start < 2


def test_every_sign_has_a_level():
    assert all(level in ("low", "medium", "high") for level, _ in SIGNS.values())
