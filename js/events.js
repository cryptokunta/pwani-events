/* Pawnee Events — weekly digest data.
 * Edit this file to change the city, week range, and event list.
 * Loaded as a script (not fetch) so the page also works from file://.
 */
window.PAWNEE = {
  city: "Pawnee",
  weekLabel: "30 Nov – 6 Dec 2026",
  weekStart: "2026-11-30",
  weekEnd: "2026-12-06",
  isoWeek: "2026-W49",
  submitMailto: "mailto:submit@example.com?subject=Event%20submission%20(Pawnee%20Events)",
  categories: [
    { id: "run-clubs", label: "Run Clubs" },
    { id: "tech-meetups", label: "Tech Meetups" },
    { id: "food-pop-ups", label: "Food Pop-ups" },
    { id: "arts", label: "Arts" },
    { id: "networking", label: "Networking" },
    { id: "business-breakfasts", label: "Business Breakfasts" },
    { id: "workshops", label: "Workshops" },
    { id: "markets", label: "Markets" }
  ],
  events: [
    {
      id: "sunrise-5k",
      name: "Sunrise 5K",
      venue: "Riverfront Trail",
      date: "2026-12-01",
      category: "run-clubs",
      flyer: "assets/flyers/sunrise-5k.svg",
      placeholder: true,
      alt: "Placeholder flyer for Sunrise 5K at Riverfront Trail, Tuesday 1 December"
    },
    {
      id: "weekend-long-run",
      name: "Weekend Long Run",
      venue: "Pawnee Park",
      date: "2026-12-05",
      category: "run-clubs",
      flyer: "assets/flyers/weekend-long-run.svg",
      placeholder: true,
      alt: "Placeholder flyer for Weekend Long Run at Pawnee Park, Saturday 5 December"
    },
    {
      id: "civic-tech-open-hours",
      name: "Civic Tech Open Hours",
      venue: "City Hall Annex",
      date: "2026-12-02",
      category: "tech-meetups",
      flyer: "assets/flyers/civic-tech-open-hours.svg",
      placeholder: true,
      alt: "Placeholder flyer for Civic Tech Open Hours at City Hall Annex, Wednesday 2 December"
    },
    {
      id: "python-study-circle",
      name: "Python Study Circle",
      venue: "Co-work Lot 12",
      date: "2026-12-03",
      category: "tech-meetups",
      flyer: "assets/flyers/python-study-circle.svg",
      placeholder: true,
      alt: "Placeholder flyer for Python Study Circle at Co-work Lot 12, Thursday 3 December"
    },
    {
      id: "frontend-friday",
      name: "Frontend Friday",
      venue: "Pawnee Library Lab",
      date: "2026-12-04",
      category: "tech-meetups",
      flyer: "assets/flyers/frontend-friday.svg",
      placeholder: true,
      alt: "Placeholder flyer for Frontend Friday at Pawnee Library Lab, Friday 4 December"
    },
    {
      id: "night-market-tacos",
      name: "Night Market Tacos",
      venue: "Harvest Square",
      date: "2026-12-04",
      category: "food-pop-ups",
      flyer: "assets/flyers/night-market-tacos.svg",
      placeholder: true,
      alt: "Placeholder flyer for Night Market Tacos at Harvest Square, Friday 4 December"
    },
    {
      id: "sourdough-stall",
      name: "Sourdough Stall",
      venue: "West Market",
      date: "2026-12-05",
      category: "food-pop-ups",
      flyer: "assets/flyers/sourdough-stall.svg",
      placeholder: true,
      alt: "Placeholder flyer for Sourdough Stall at West Market, Saturday 5 December"
    },
    {
      id: "community-potluck",
      name: "Community Potluck",
      venue: "Lot 12 Courtyard",
      date: "2026-12-06",
      category: "food-pop-ups",
      flyer: "assets/flyers/community-potluck.svg",
      placeholder: true,
      alt: "Placeholder flyer for Community Potluck at Lot 12 Courtyard, Sunday 6 December"
    },
    {
      id: "printmakers-open-studio",
      name: "Printmakers Open Studio",
      venue: "Warehouse 7",
      date: "2026-12-02",
      category: "arts",
      flyer: "assets/flyers/printmakers-open-studio.svg",
      placeholder: true,
      alt: "Placeholder flyer for Printmakers Open Studio at Warehouse 7, Wednesday 2 December"
    },
    {
      id: "community-mural-day",
      name: "Community Mural Day",
      venue: "South Wall",
      date: "2026-12-05",
      category: "arts",
      flyer: "assets/flyers/community-mural-day.svg",
      placeholder: true,
      alt: "Placeholder flyer for Community Mural Day at South Wall, Saturday 5 December"
    },
    {
      id: "poetry-afternoon",
      name: "Poetry Afternoon",
      venue: "Pawnee Library",
      date: "2026-12-06",
      category: "arts",
      flyer: "assets/flyers/poetry-afternoon.svg",
      placeholder: true,
      alt: "Placeholder flyer for Poetry Afternoon at Pawnee Library, Sunday 6 December"
    },
    {
      id: "newcomers-coffee",
      name: "Newcomers Coffee",
      venue: "Town Hall Foyer",
      date: "2026-11-30",
      category: "networking",
      flyer: "assets/flyers/newcomers-coffee.svg",
      placeholder: true,
      alt: "Placeholder flyer for Newcomers Coffee at Town Hall Foyer, Monday 30 November"
    },
    {
      id: "founders-lunch-table",
      name: "Founders Lunch Table",
      venue: "The Commons",
      date: "2026-12-03",
      category: "networking",
      flyer: "assets/flyers/founders-lunch-table.svg",
      placeholder: true,
      alt: "Placeholder flyer for Founders Lunch Table at The Commons, Thursday 3 December"
    },
    {
      id: "chamber-breakfast",
      name: "Chamber Breakfast",
      venue: "Civic Center",
      date: "2026-12-01",
      category: "business-breakfasts",
      flyer: "assets/flyers/chamber-breakfast.svg",
      placeholder: true,
      alt: "Placeholder flyer for Chamber Breakfast at Civic Center, Tuesday 1 December"
    },
    {
      id: "small-business-roundtable",
      name: "Small Business Roundtable",
      venue: "Lot 12",
      date: "2026-12-04",
      category: "business-breakfasts",
      flyer: "assets/flyers/small-business-roundtable.svg",
      placeholder: true,
      alt: "Placeholder flyer for Small Business Roundtable at Lot 12, Friday 4 December"
    },
    {
      id: "intro-to-composting",
      name: "Intro to Composting",
      venue: "Community Garden",
      date: "2026-12-02",
      category: "workshops",
      flyer: "assets/flyers/intro-to-composting.svg",
      placeholder: true,
      alt: "Placeholder flyer for Intro to Composting at Community Garden, Wednesday 2 December"
    },
    {
      id: "bike-repair-clinic",
      name: "Bike Repair Clinic",
      venue: "Cycle Shed",
      date: "2026-12-05",
      category: "workshops",
      flyer: "assets/flyers/bike-repair-clinic.svg",
      placeholder: true,
      alt: "Placeholder flyer for Bike Repair Clinic at Cycle Shed, Saturday 5 December"
    },
    {
      id: "zine-making-workshop",
      name: "Zine-making Workshop",
      venue: "Warehouse 7",
      date: "2026-12-06",
      category: "workshops",
      flyer: "assets/flyers/zine-making-workshop.svg",
      placeholder: true,
      alt: "Placeholder flyer for Zine-making Workshop at Warehouse 7, Sunday 6 December"
    },
    {
      id: "midweek-produce-stall",
      name: "Midweek Produce Stall",
      venue: "Harvest Square",
      date: "2026-12-02",
      category: "markets",
      flyer: "assets/flyers/midweek-produce-stall.svg",
      placeholder: true,
      alt: "Placeholder flyer for Midweek Produce Stall at Harvest Square, Wednesday 2 December"
    },
    {
      id: "saturday-farmers-market",
      name: "Saturday Farmers Market",
      venue: "Pawnee Green",
      date: "2026-12-05",
      category: "markets",
      flyer: "assets/flyers/saturday-farmers-market.svg",
      placeholder: true,
      alt: "Placeholder flyer for Saturday Farmers Market at Pawnee Green, Saturday 5 December"
    },
    {
      id: "craft-fair",
      name: "Craft Fair",
      venue: "Town Hall Lawn",
      date: "2026-12-06",
      category: "markets",
      flyer: "assets/flyers/craft-fair.svg",
      placeholder: true,
      alt: "Placeholder flyer for Craft Fair at Town Hall Lawn, Sunday 6 December"
    }
  ]
};
