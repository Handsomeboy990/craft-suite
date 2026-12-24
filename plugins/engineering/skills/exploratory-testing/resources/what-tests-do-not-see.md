# What tests do not see

The charter of `SKILL.md` section 4b, with the questions that turn each line
into a finding. Every answer is an observation: what was entered, what the
product did, what a user would conclude.

## Local formats

The market is the product's, named in the brief. For each format, the rule
comes from a current official source, cited with the date it was read:
numbering plans change, as some countries' did recently, and a rule from
memory is how a form rejects every real customer.

- Enter a real-shaped phone number, typed, with and without the country
  prefix and with the spaces people use. Is it accepted, stored once, and
  displayed back the way people write it?
- Enter an amount with the market's decimal and thousands separators. Is it
  read as the person meant? Is the currency shown where people expect it,
  before or after, with or without a space?
- Enter a date the way the market writes it. Is day and month order right on
  screen, in an e-mail and in an export?
- Book or schedule across midnight and across a time zone the product
  serves. Does every screen show the same moment?
- Enter a long name, a name with an apostrophe and accents, an address with
  no postcode where the market has none.

## Demo data

- Open every screen with the demo data loaded. Which one is empty, shows a
  zero, or a chart with one point? Each is a finding: the demo shows the
  product failing.
- Could any record pass for a real person, a real company or a real figure?
  It must be fictional, and labelled as demo where a viewer could be misled.
- Does the data include the cases the market really has: the long name, the
  missing optional field, the second currency, the cancelled order?

## Entry points

- Create a first account from the public entry, on a phone. How many steps,
  and which one asks for something the person does not have to hand?
- Use the forgotten password or code flow end to end, including the message
  that arrives.
- Open an invitation or a shared link on a device where nobody is signed in.
- What does the first empty screen say to do next?

## Who is told

- For each event that matters to someone else, a sale, a booking, a report,
  a decision: who is notified, by which channel, and can they answer?
- What happens when the notification cannot be delivered?

## After the day

- Lose the network mid-task. Is the work kept, and is the person told?
- Use a throttled connection on the main journey.
- Open the product after a new version is deployed, in a browser that had
  the old one. Is the new code served, and is anything stored lost?

## The real place

- Open the deployed product, not the local one, on a phone-sized screen.
- Run its main journey end to end, with a real-shaped account.
- Record the device size, the browser and the result.
