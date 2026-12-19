QA now reports a hand-quoted schema version such as `"2"`, fractions,
booleans, and other non-integers just as `schema migrate` does, rather
than accepting a coerced value or failing to load the entry.
