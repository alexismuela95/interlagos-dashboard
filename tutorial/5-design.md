# 5. Design criteria

[Back: the dashboard in Tableau](4-tableau.md) | [Return to the start](../README.md)

This page describes the design decisions of the dashboard, based on the principles of *Storytelling with Data*, by Cole Nussbaumer Knaflic.

## Comparison

![Two charts of turns per circuit: one with default choices, with 24 bars of many colours, a legend and a grid; the other sorted, in shades of green, with Interlagos inside a box](../images/tutorial/before-after.png)

Both charts represent the same 24 values. In the sorted version, the position of Interlagos in the lower half is identified directly, without a legend.

## Decisions

1. **Scope.** The dashboard answers two questions: who has won at Interlagos, and what the circuit is like. Other F1DB data, such as pit stops and qualifying times, was left out.
2. **Reduction of visual elements.** Legends and borders were removed, and only three thin guide lines remain. The city is drawn in dark greys as context.
3. **Colour with a single meaning.** Green and yellow, the colours of Brazil, represent time: the more recent the win, the stronger the colour. Sector 1 is identified in blue.
4. **Direct labels.** The year and the driver are written inside each bar, so a legend is not required.
5. **Order.** Bars are sorted from the highest to the lowest value. The winners are listed by year.
6. **Hierarchy.** The title and the track are the largest elements, followed by the winners and the results by team and driver.

## Corrections to the original version

When I reviewed my [first version on Tableau Public](https://public.tableau.com/app/profile/bryan.muela/viz/InterlagosGPDataMap/engBrazilcircuit), I corrected two points:

- **The turns axis starts at zero.** It originally started near 8, which exaggerated the differences between circuits. In a bar chart, the length of the bar must be proportional to the value.
- **"Champions" was replaced by "Winners".** The table shows the winners of this race, not the season champions.

One limitation remains: dark green has low contrast on black, so the first years of the winners table are harder to read.

## Application to other charts

1. Define the question in one sentence.
2. Set all the elements in grey.
3. Apply colour only to the data that answers the question.
4. Replace the legend with direct labels.
5. Check with another person that the main message is understood.
