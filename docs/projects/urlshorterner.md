
# video link: https://www.youtube.com/watch?v=J2PDV1vjV0I

# Description
**Dynamic Links** is a simple, flexible link management platform that makes sharing and managing URLs easier.

Create memorable links, use custom aliases, and redirect visitors to your destinations through a single domain. Manage your links centrally and update destinations without changing the URLs you've already shared.

Powered by Cloudflare Workers and D1.




# Technology Stack
- Cloudflare Workers (JavaScript)
- CLoudflare D1 (SQLite)
- Custom Domain


Project details

Name: links

Website: https://go.gelira.dev

Category: Developer Tools / URL Management

Short description: A lightweight URL shortener and dynamic link management platform.

Tagline: One link. Endless possibilities.



# Deployment

## create a D1 database
- Name: lab
- Data location, Provide a hint: Asia Pacific
-- tap create

## go to d1 console and create table 
CREATE TABLE links (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slug TEXT NOT NULL UNIQUE,
    destination TEXT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);



CREATE TABLE clicks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    link_id INTEGER NOT NULL,
    clicked_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (link_id) REFERENCES links(id)
)
-- then execute

## Go to explore data
- add data



# Cloudflare Workers
- Compute -> Workers & Pages
- Create application -> Start with Hello World -> deploy
- Bindings -> add bindings -> 
-- variable name: lab
-- D1 Database: lab
-- Use production values
- Add Binding

# add domain optional (skip)
- 


## edit code and copy below 

- edit env

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);

    // Homepage
    if (url.pathname === "/") {
      return Response.json({
        name: "Gelira Links",
        status: "online"
      });
    }

    // Allow GET and HEAD only
    if (!["GET", "HEAD"].includes(request.method)) {
      return new Response("Method Not Allowed", {
        status: 405,
        headers: { Allow: "GET, HEAD" }
      });
    }

    // Extract slug
    const slug = url.pathname.slice(1);

    if (!slug || slug.includes("/") || slug.length > 100) {
      return new Response("Invalid link", { status: 400 });
    }

    try {
      // Find link in D1
      const link = await env.links
        .prepare(
          "SELECT id, destination FROM links WHERE slug = ? LIMIT 1"
        )
        .bind(slug)
        .first();

      if (!link) {
        return new Response("Link not found", {
          status: 404
        });
      }

      // Validate destination
      let destination;

      try {
        destination = new URL(link.destination);
      } catch {
        return new Response("Invalid destination", {
          status: 500
        });
      }

      if (!["https:", "http:"].includes(destination.protocol)) {
        return new Response("Invalid destination", {
          status: 500
        });
      }

      // Record click (GET requests only)
      if (request.method === "GET") {
        await env.links
          .prepare(
            "INSERT INTO clicks (link_id) VALUES (?)"
          )
          .bind(link.id)
          .run();
      }

      // Redirect
      return Response.redirect(destination.toString(), 302);

    } catch (error) {
      console.error("D1 error:", error);

      return new Response("Internal Server Error", {
        status: 500
      });
    }
  }
};


-- test and deploy