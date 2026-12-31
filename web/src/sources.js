// Where the advice behind each sign comes from.
const FIVE_SIGNS =
  "https://gulfnews.com/uae/uae-warns-jobseekers-of-five-red-flags-that-could-signal-a-fake-job-offer-1.500747157";
const HIGH_PAY =
  "https://gulfnews.com/uae/high-paying-uae-job-offer-mohre-warns-job-seekers-about-recruitment-scams-1.500634931";
export const GOVERNMENT =
  "https://u.ae/en/information-and-services/visa-and-emirates-id/tips-to-avoid-labour-and-visa-fraud";

const LATER_WARNING = ["instant_job", "easy_money", "identity_papers"];

export function sourceLink(sign) {
  if (sign.source === "u.ae") return GOVERNMENT;
  if (sign.source === "mohre") return LATER_WARNING.includes(sign.id) ? HIGH_PAY : FIVE_SIGNS;
  return null;
}
