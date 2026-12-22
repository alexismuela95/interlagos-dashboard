# 5. Tell a story with the data

[Back: the dashboard in Tableau](4-tableau.md) | [Start again](../README.md)

A correct chart can still be hard to read. These are the decisions that turned the tables into a dashboard.

## Same data, two charts

![Two charts of turns per circuit: one with default choices, with 24 bars of many colours, a legend and a grid; the other sorted, in shades of green, with Interlagos inside a box](../images/tutorial/before-after.png)

Both charts have the same 24 numbers. On the left you search. On the right you see that Interlagos sits in the lower half.

## The six decisions

**1. Start with one question.** Mine was: who has won at Interlagos, and what is the track like? What does not answer it stays out. F1DB has pit stops and qualifying times, and none of them are here.

**2. Remove what does not inform.** No legend, no borders, and only three thin guide lines. The city is in dark greys, so it gives context and stays quiet.

**3. Give each colour one job.** Green and yellow are the colours of Brazil, and they show time: the stronger the colour, the more recent the win. Blue appears only in sector 1. If a colour means nothing, use grey.

**4. Write on the data.** The year and the driver go inside each bar. Nobody has to travel to a legend and back.

**5. Show the order.** Bars go from most to fewest, so the ranking reads by itself. The winners go by year, because there the order is time.

**6. Guide the eye.** The title and the track are the largest things. The eye enters there, and then moves right to the winners and the teams.

## What I corrected later

A good story is also an honest one. When I looked again at my [first version on Tableau Public](https://public.tableau.com/app/profile/bryan.muela/viz/InterlagosGPDataMap/engBrazilcircuit), I changed this:

- **The turns axis now starts at zero.** It started near 8 to save space, and that made a circuit with 10 turns look almost empty. Bars must start at zero, because the eye compares their length.
- **"Champions" became "Winners".** They won this race, not the season. A label must say exactly what the data says.

One thing can still improve: dark green on black is hard to read, so the first years of the winners table are the weakest part.

## Try it on your own chart

1. Write the question in one sentence.
2. Turn everything grey.
3. Colour only what answers the question.
4. Delete the legend and write the labels on the data.
5. Show it to someone for five seconds and ask what they remember.

To learn more, I recommend the book *Storytelling with Data*, by Cole Nussbaumer Knaflic.
