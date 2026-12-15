# UI/UX design specification

The screen-level spec is `11_Application_Backend/APP_2_SPEC.md`. This page records the design system as built (`11_Application_Backend/Frontend/styles.css`).

| Aspect | Decision |
|---|---|
| Language and direction | Arabic right-to-left first, English left-to-right; one toggle switches the whole page. Both dictionaries have the same keys (`i18n.js`). |
| Screens | فحصك / Check, الدراسة / Study, الأمان / Trust, الأكل / Food |
| Type | System fonts only (Segoe UI, SF Pro, IBM Plex Sans Arabic if installed, Tahoma); nothing downloaded |
| Colour | Light and dark themes from the operating-system setting, as CSS variables; chart series use a colour-blind-checked pair (blue `#257de0`, orange `#f47230`) |
| States | Trust states shown with icon, word and colour together, never colour alone |
| Numbers | A risk is shown only for the two supported states; abstaining states show the reason and the next step |
| Food | Daily meters for sodium, saturated fat and fiber against the warehouse limit; each dish opens to its standardized recipe and source |
| Responsive | Checked at desktop width and at 375 px; no horizontal overflow |
| Motion | Transitions off when the system asks for reduced motion |
| Honesty | Every result says it is not a diagnosis; synthetic test data is labelled on the Trust and Food screens |

Not done: testing with real users (no usability study in 2.0) and a review by a clinician.
