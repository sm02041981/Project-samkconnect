# PlayLib - Toy & Book Library

A modern, subscription-based toy and book library website built with Next.js, React, and Tailwind CSS.

## Features
- **Customer Journey**: Seamless flow from browsing the catalog to subscribing and managing rentals.
- **Catalog System**: View toys and books, filter by category and age, and see real-time availability.
- **Subscription Plans**: Quarterly, Half-Yearly, and Annual plans with transparent pricing.
- **User Dashboard**: Manage subscriptions, view rental history, check remaining swaps, and see notifications.
- **Admin Inventory Dashboard**: Track inventory using 9-digit barcodes, manage lifecycle stages, and view analytics reports.

---

## 🚀 How to Run Locally (Step-by-Step Guidance)

### Prerequisites
Make sure you have [Node.js](https://nodejs.org/) (version 18 or higher recommended) installed on your computer.

### Step 1: Install Dependencies
Open your terminal, navigate to the `toy-library` folder, and install the required packages:

```bash
cd toy-library
npm install
```

### Step 2: Start the Development Server
Run the following command to start the Next.js development server:

```bash
npm run dev
```

### Step 3: Open the Website
Open your browser and navigate to [http://localhost:3000](http://localhost:3000). You should now see the PlayLib website running locally!

---

## 🌍 How to Deploy to a Hosting Site

Since this project is built with Next.js, the easiest and most optimized way to deploy it is using **Vercel** (the creators of Next.js). You can also use **Netlify** or other standard hosting platforms that support Node.js/Next.js.

### Option 1: Deploying via Vercel (Recommended)

1. **Push your code to GitHub** (or GitLab/Bitbucket).
2. Go to [Vercel](https://vercel.com/) and sign up or log in.
3. Click on **"Add New..."** and select **"Project"**.
4. Import your repository from GitHub.
5. In the configuration settings, Vercel will automatically detect that it's a Next.js project. You don't need to change the build commands (`npm run build`).
6. Ensure the "Root Directory" is set to `toy-library` if your Next.js app is inside a folder, or leave it blank if the app is at the root of your repo.
7. Click **"Deploy"**. Vercel will build and deploy your site, providing you with a live URL within minutes.

### Option 2: Deploying via Netlify

1. **Push your code to GitHub**.
2. Go to [Netlify](https://www.netlify.com/) and sign up or log in.
3. Click on **"Add new site"** -> **"Import an existing project"**.
4. Connect to your GitHub account and select your repository.
5. Set the **Base directory** to `toy-library` (if applicable).
6. Set the **Build command** to `npm run build`.
7. Set the **Publish directory** to `.next` (Netlify usually detects this automatically for Next.js via their Essential Next.js plugin).
8. Click **"Deploy site"**.

### Option 3: Traditional Node.js Server Hosting (e.g., DigitalOcean, AWS, Heroku)

If you are deploying to a standard VPS or server:
1. Clone the repository on your server.
2. Run `npm install` inside the `toy-library` directory.
3. Run `npm run build` to create the production build.
4. Run `npm run start` to start the production server (usually defaults to port 3000).
5. Use a process manager like `pm2` (`pm2 start npm --name "playlib" -- start`) to keep the app running in the background.
6. Configure a reverse proxy (like Nginx) to route traffic from port 80/443 to your app's port (3000).
