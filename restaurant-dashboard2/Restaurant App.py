#!/usr/bin/env python
# coding: utf-8

# In[ ]:


#import libraries
import pandas as pd


# In[ ]:


#load data
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

df = pd.read_csv(BASE_DIR / "restaurants.csv")


# In[ ]:


#CREATE APP
import streamlit as st
import plotly.express as px


# In[ ]:


#create page
st.title('A Taste of the Data – Exploring Global Restaurant Trends, Pricing, and Customer Ratings')
st.write("""
This dashboard explores the relationship between restaurant characteristics and customer ratings while identifying broader trends in the global restaurant market. 
In particular, I will explore which cities have the highest rated restaurants, whether higher-priced restaurants consistently receive better ratings, and which cuisines are most popular.
""")


# In[ ]:


#sidebar filters
#country filter
countries = ['All'] + sorted(df['Country Name'].unique().tolist())
selected_country = st.sidebar.selectbox('Select Country', countries)

#city filter
city_options = sorted(df['City'].dropna().unique().tolist())
selected_city = st.sidebar.multiselect('Select City', city_options, default=[])

#price filter
price_options = sorted(df["Price range"].unique())
selected_price = st.sidebar.multiselect("Select Price Range", price_options, default=price_options)

#cuisine filter for restaurants with multiple cuisines
#extract individual cuisines from combined cuisine entries
cuisine_options = sorted(
    set(
        cuisine.strip()
        for cuisines in df['Cuisines'].dropna()
        for cuisine in cuisines.split(',')
        if cuisine.strip()
    )
)

selected_cuisine = st.sidebar.multiselect(
    "Select Cuisine",
    options=cuisine_options,
    default=[],
    placeholder="All cuisines"
)

#apply filters
filtered = df.copy()

if selected_country != "All":
    filtered = filtered[
        filtered["Country Name"] == selected_country]

if selected_city:
    filtered = filtered[
        filtered['City'].isin(selected_city)]

if selected_price:
    filtered = filtered[
        filtered["Price range"].isin(selected_price)
    ]

if selected_cuisine:
    filtered = filtered[
        filtered['Cuisines'].apply(
            lambda x: any(
                cuisine.strip() in selected_cuisine
                for cuisine in x.split(',')
            ) if pd.notna(x) else False
        )
    ]


# In[ ]:


#KPI Cards
st.subheader("Restaurant Overview")
st.caption("""
A summary of restaurant statistics based on the currently selected filters,
including total restaurants, average rating, total votes, and average votes.
The restaurant dataset provides an opportunity to explore the relationship between restaurant characteristics, popularity, and customer satisfaction across different markets. 
With more than 7,000 restaurant records and over 140 unique cuisine types, the dataset captures a variety of restaurants, cuisines, price categories, and customer ratings.
""")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Restaurants",
    f"{len(filtered):,}"
)

col2.metric(
    "Average Rating",
    f"{filtered['Aggregate rating'].mean():.2f}"
)

col3.metric(
    "Total Votes",
    f"{filtered['Votes'].sum():,}"
)

col4.metric(
    "Average Votes per Restaurant",
    f"{filtered['Votes'].mean():.1f}"
)

st.divider()


# In[ ]:


#Restaurant Map
st.subheader("Restaurant Locations and Ratings")
st.caption("""
This restaurant point map has each dot representing an individual restaurant. Red coloring indicates lower ratings
and blue coloring indicates higher ratings.
""")

map_data = filtered[
    [
        'Restaurant Name',
        'Latitude',
        'Longitude',
        'Aggregate rating',
        'City',
        'Cuisines',
        'Votes',
        'Price range'
    ]
].copy()

fig_map = px.scatter_map(
    map_data,
    lat='Latitude',
    lon='Longitude',
    color='Aggregate rating',
    hover_name='Restaurant Name',
    hover_data={
        'City': True,
        'Cuisines': True,
        'Aggregate rating': True,
        'Votes': True,
        'Price range': True,
        'Latitude': False,
        'Longitude': False
    },
    color_continuous_scale='RdBu',
    range_color=[0, 5],
    zoom=1,
    height=600,
    title='Majority of Restaurants are located in India'
)

fig_map.update_traces(
    marker=dict(
        size=6,
        opacity=0.65
    )
)

fig_map.update_layout(
    map_style='open-street-map',
    margin=dict(l=0, r=0, t=50, b=0)
)

st.plotly_chart(fig_map, use_container_width=True)

st.caption("""
India accounts for approximately 88% of all restaurant listings, while the reamining restaurants are heavily
centered around the United States, United Kingdom, Brazil, and South Africa.

After seeing where restaurants are represented, we can investigate whether customer ratings differ accross countries.
First, let's see the distribution of the number of votes in the data.
""")

st.divider()


# In[ ]:


#number of votes vs. aggregate rating
st.subheader("Is there a relationship between the number of customer votes a restaurant receives and its aggregate rating?")
st.caption("""
This scatter plot explores the relationship between the number of customer votes a restaurant receives and its aggregate rating. 
A positive relationship is apparent, with restaurants receiving a greater number of votes generally tending to have higher aggregate ratings. 
The Spearman correlation coefficient of 0.682 indicates a relatively strong positive association between the two variables.
""")

#exclude restaurants with zero votes or unrated restaurants
votes_data = filtered[(filtered["Votes"] > 0) & (filtered["Aggregate rating"])].copy()

fig_votes = px.scatter(
    votes_data,
    x="Votes",
    y="Aggregate rating",
    color="Price range",
    color_continuous_scale="Blues",
    hover_name="Restaurant Name",
    hover_data={
        "City": True,
        "Cuisines": True,
        "Votes": True,
        "Aggregate rating": True
    },
    log_x=True, #do log b/c vote counts are heavily skewed
    opacity=0.5,
    title="Relationship Between Customer Votes and Restaurant Ratings",
    labels={
        "Votes": "Number of Customer Votes (Log Scale)",
        "Aggregate rating": "Aggregate Rating",
        "Price range": "Price Range"
    }
)

fig_votes.update_layout(
    height=550,
    xaxis_title="Number of Votes (Logarithmic Scale)",
    yaxis_title="Aggregate Rating"
)

st.plotly_chart(fig_votes, use_container_width=True)

#Spearman correlation between votes and ratings
correlation = votes_data["Votes"].corr(
    votes_data["Aggregate rating"],
    method="spearman"
)

st.metric("Spearman Correlation", f"{correlation:.3f}")


st.caption("""
The visualization also reveals that restaurants with relatively few votes tend to have a wider range of ratings, while restaurants receiving 
larger numbers of votes are more concentrated around ratings between approximately 3.5 and 4.5. 
This suggests that restaurants with greater customer engagement tend to receive more consistently positive ratings within this dataset.
""")

st.divider()


# In[ ]:


#distribution of restaurant votes
st.subheader("""
How are customer votes distributed across restaurants? Are most restaurants receiving substantial customer engagement, or are votes concentrated among a small number of establishments?
""")
st.caption("""
This histogram illustrates the distribution of customer votes across restaurants, using a logarithmic scale on the x-axis to accommodate the wide 
range of vote counts. The y-axis represents the number of restaurants within each vote-count interval. 
""")

votes=df.copy()
votes = votes[votes["Votes"].notna() & (votes["Votes"] > 0)].copy()

#log transformation
import numpy as np
votes["Log Votes"] = np.log10(votes["Votes"])


fig_distribution = px.histogram(
    votes,
    x="Log Votes",
    nbins=50,
    title="Distribution of Customer Votes Across Restaurants",
    labels={
        "Votes": "Number of Votes (Log Scale)",
        "count": "Number of Restaurants"
    }
)

fig_distribution.update_layout(
    height=500,
    xaxis=dict(
        title="Number of Customer Votes (Log Scale)",
        tickmode="array",
        tickvals=[0, 1, 2, 3, 4, 5],
        ticktext=["1", "10", "100", "1,000", "10,000", "100,000"]
    ),
    yaxis_title="Number of Restaurants",
    bargap=0.1
)

st.plotly_chart(fig_distribution, use_container_width=True)

st.caption("""
The majority of restaurants are concentrated in the lower-to-middle vote ranges, particularly between approximately 10 and 200 votes. 
This suggests that customer engagement is relatively limited for many restaurants in the dataset. Furthermore, as the number of votes increases beyond approximately 200–500, 
the number of restaurants generally declines. This indicates that restaurants with very high customer engagement are considerably less common.

A higher vote count does not necessarily indicate a higher restaurant rating. 
It reflects greater customer participation, rather than customer satisfaction.
""")

st.divider()


# In[ ]:


#average restaurant rating by country
st.subheader("How do restaurant ratings vary across different countries and cities?")
st.caption("""
This bar chart shows the average restaurant rating by country. The highest average restaurant rating is in the Philippines, with an average rating
of 4.47. The lowest average restaurant rating is in India, with an average rating of 3.35. 
""")

country_summary = (
    filtered.groupby("Country Name")
    .agg(
        Average_Rating=("Aggregate rating", "mean"),
        Restaurant_Count=("Restaurant Name", "count"),
        Total_Votes=("Votes", "sum")
    )
    .reset_index()
    .sort_values("Average_Rating", ascending=False)
)

fig_country = px.bar(
    country_summary,
    x="Country Name",
    y="Average_Rating",
    color="Average_Rating",
    color_continuous_scale='RdBu',
    hover_data={
        "Average_Rating": ":.2f",
        "Restaurant_Count": ":,",
        "Total_Votes": ":,",
        "Country Name": True
    },
    title="The Philippines has the Highest Average Restaurant Rating"
)

fig_country.update_layout(
    xaxis_title="Country",
    yaxis_title="Average Rating",
    yaxis_range=[0, 5],
    xaxis_tickangle=-45
)

st.plotly_chart(fig_country, use_container_width=True)

st.caption("""
The Philippines had the highest average restaurant rating at 4.47, based on 22 restaurants and approximately 9,000 votes, 
while India had the lowest average rating at 3.35, representing approximately 6,500 restaurants and over one million votes. 

These findings demonstrate that restaurant ratings vary across geographic markets, but the differences may reflect sample 
composition and selection bias rather than actual differences in overall customer satisfaction between countries.

Beyond geographic differences, another important question is whether restaurant pricing is associated with customer satisfaction.
""")

st.divider()


# In[ ]:


# Restaurant pricing vs. ratings
st.subheader("Is Restaurant Pricing Associated with Customer Ratings?")
st.caption("""
This box plot shows how customer ratings vary within each price category (1-4). 
The median rating appears to rise as price range increases, suggesting that more expensive restaurants tend to receive 
higher ratings in this dataset.
""")

#ensure price range is treated as categorical
price_data = filtered.copy()
price_data["Price range"] = price_data["Price range"].astype(str)

#define colors: lowest price = red, highest price = blue
price_colors = {
    "1": "#EF4444",  # Red - lowest
    "2": "#FCA5A5",  # Light red/pink
    "3": "#60A5FA",  # Light blue
    "4": "#1D4ED8"   # Dark blue - highest
}

#box plot
fig_price = px.box(
    price_data,
    x="Price range",
    y="Aggregate rating",
    color="Price range",
    category_orders={"Price range": ["1", "2", "3", "4"]},
    color_discrete_map=price_colors,
    points="outliers", #focus on distribution of data without overcrowding
    hover_data={
        "Restaurant Name": True,
        "City": True,
        "Cuisines": True,
        "Aggregate rating": ":.2f",
        "Price range": True
    },
    title="Restaurant Ratings by Price Range"
)

fig_price.update_layout(
    xaxis_title="Price Range (1 = Lowest, 4 = Highest)",
    yaxis_title="Aggregate Rating",
    yaxis_range=[0, 5],
    showlegend=False
)

st.plotly_chart(fig_price, use_container_width=True)

#report median values
median_ratings = (
    filtered.groupby("Price range")["Aggregate rating"]
    .median()
    .reset_index()
)

st.write("Median Rating by Price Range")
st.dataframe(median_ratings)

st.caption("""
The box plot suggests a positive association between restaurant price range and aggregate rating. 
These findings indicate an association between pricing and customer ratings, but do not establish that price directly influences customer satisfaction.

While pricing provides one perspective on customer satisfaction, cuisine type offers another opportunity to 
investigate differences in restaurant popularity and ratings.
""")

st.divider()


# In[ ]:


#which cuisines are most popular?
#split multiple cuisines into separate rows to account for each individual cuisine type
cuisine_data = filtered.copy()
cuisine_data["Cuisines"] = cuisine_data["Cuisines"].str.split(", ")
cuisine_data = cuisine_data.explode("Cuisines")

#count restaurants/listings per cuisine
st.subheader("Which cuisines are most popular, and how do their ratings compare?")
st.caption("""
There are over 140 unique cuisine types defined in this dataset, highliting the diversity of restaurants represented. 
We can look at the top 15 most popular cuisines and the
number of restaurants there are of each type. To further explore our question, we can see how highly rated the restaurants are
that serve those cuisines.
""")

cuisine_counts = (
    cuisine_data.groupby("Cuisines")
    .size()
    .reset_index(name="Restaurant Count")
)

#show top 15 most popular cuisines
top_cuisines = cuisine_counts.sort_values("Restaurant Count", ascending=False).head(15)

#horizontal bar chart
fig_cuisine_count = px.bar(
    top_cuisines.sort_values("Restaurant Count"),
    x="Restaurant Count",
    y="Cuisines",
    title="Top 15 Most Popular Cuisines",
    color="Restaurant Count",
    color_continuous_scale="Blues",
    labels={
        "Cuisines": "Cuisine",
        "Restaurant Count": "Number of Restaurants"
    }
)

fig_cuisine_count.update_layout(
    yaxis_title="Cuisine",
    xaxis_title="Number of Restaurants",
    coloraxis_showscale=False
)


# In[ ]:


#compare aggregate ratings of the top 15 cuisines
rated_cuisines=cuisine_data.copy()

#calculate average rating for each cuisine
cuisine_ratings = (
    rated_cuisines.groupby("Cuisines")["Aggregate rating"]
    .mean()
    .round(2)
    .reset_index()
)

#keep only the top 15 most popular cuisines
top_cuisine_ratings = cuisine_ratings[
    cuisine_ratings["Cuisines"].isin(top_cuisines["Cuisines"])
]

#sort by average rating
top_cuisine_ratings = top_cuisine_ratings.sort_values(
    "Aggregate rating", ascending=True
)

#average rating bar chart
fig_cuisine_rating = px.bar(
    top_cuisine_ratings,
    x="Aggregate rating",
    y="Cuisines",
    title="Average Ratings by Popular Cuisine",
    color="Aggregate rating",
    color_continuous_scale="Blues",
    range_color=[0, 5],
    labels={
        "Cuisines": "Cuisine",
        "Aggregate rating": "Average Rating"
    }
)

fig_cuisine_rating.update_layout(
    xaxis_title="Average Aggregate Rating (out of 5)",
    yaxis_title="Cuisine")


# In[ ]:


#place graphs side-by-side
col1, col2 = st.columns(2)

with col1:
    st.plotly_chart(
        fig_cuisine_count,
        use_container_width=True,
        key='cuisine_count_chart'
    )

with col2:
    st.plotly_chart(
        fig_cuisine_rating,
        use_container_width=True,
        key='cuisine_rating_chart'
    )

st.caption("""
North Indian cuisine was the most represented cuisine in the dataset, followed by Chinese and Fast Food. 
Other frequently represented cuisines included Mughlai, Italian, Continental, Cafe, Desserts, and Bakery. 

When comparing average ratings among the 15 most represented cuisines, American and Italian cuisines appeared to have some of the highest average ratings, 
while North Indian and Chinese cuisines, despite being the most represented, did not have the highest average ratings. 
""")

st.divider()


# In[ ]:


#modeling
st.subheader("To what extent can restaurant characteristics explain differences in customer ratings, and which features have the greatest predictive importance?")
st.caption("""
Model performance comparison

Linear Regression vs. Random Forest.
Metrics: MAE, RMSE, R²
""")


#create models
model_df = df.copy()


#convert numerical columns
numeric_cols = [
    "Aggregate rating",
    "Votes",
    "Price range",
    "Average Cost for two"
]

for col in numeric_cols:
    if col in model_df.columns:
        model_df[col] = pd.to_numeric(
            model_df[col], errors="coerce"
        )

#remove unrated restaurants
model_df = model_df[
    model_df["Aggregate rating"].notna() &
    (model_df["Aggregate rating"] > 0)
].copy()

# Log-transform votes
model_df["Votes_log"] = np.log1p(
    model_df["Votes"].fillna(0)
)

# Identify the 15 most common individual cuisines
top_cuisines = (
    model_df["Cuisines"]
    .str.split(", ")
    .explode()
    .str.strip()
    .value_counts()
    .head(15)
    .index
)

#create binary indicators for each cuisine
for cuisine in top_cuisines:
    model_df[f"Cuisine_{cuisine}"] = (
        model_df["Cuisines"]
        .str.split(", ")
        .apply(lambda x: cuisine in [c.strip() for c in x])
        .astype(int)
    )

#select explanatory variables
features = [
    "Votes_log",
    "Price range",
    "Average Cost for two",
    "Country Name",
    "City",
    "Has Table booking",
    "Has Online delivery"
]

#add the cuisine indicators
cuisine_features = [
    col for col in model_df.columns
    if col.startswith("Cuisine_")
]

features += cuisine_features

#keep only columns that exist
features = [
    col for col in features
    if col in model_df.columns
]

X = model_df[features]
y = model_df["Aggregate rating"]

#identify numerical and categorical features
categorical_features = [
    col for col in ["Country Name", "City",
                    "Has Table booking",
                    "Has Online delivery"]
    if col in X.columns
]

numerical_features = [
    col for col in X.columns
    if col not in categorical_features
]

#preprocessing
preprocessor = ColumnTransformer(
    transformers=[
        ("num", SimpleImputer(strategy="median"),
         numerical_features),

        ("cat", Pipeline([
            ("imputer", SimpleImputer(
                strategy="most_frequent"
            )),
            ("encoder", OneHotEncoder(
                handle_unknown="ignore"
            ))
        ]), categorical_features)
    ]
)

#train/test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.20,
    random_state=42
)

#linear Regression
linear_model = Pipeline([
    ("preprocessor", preprocessor),
    ("model", LinearRegression())
])

linear_model.fit(X_train, y_train)

#random Forest
rf_model = Pipeline([
    ("preprocessor", preprocessor),
    ("model", RandomForestRegressor(
        n_estimators=300,
        max_depth=15,
        min_samples_leaf=5,
        random_state=42,
        n_jobs=-1
    ))
])

rf_model.fit(X_train, y_train)

#evaluate model performance
def evaluate_model(model, X_test, y_test, name):

    predictions = model.predict(X_test)

    mae = mean_absolute_error(
        y_test, predictions
    )

    rmse = np.sqrt(
        mean_squared_error(y_test, predictions)
    )

    r2 = r2_score(
        y_test, predictions
    )

    return {
        "Model": name,
        "MAE": round(mae, 3),
        "RMSE": round(rmse, 3),
        "R²": round(r2, 3)
    }


results = pd.DataFrame([
    evaluate_model(
        linear_model, X_test, y_test,
        "Linear Regression"
    ),
    evaluate_model(
        rf_model, X_test, y_test,
        "Random Forest"
    )
])

st.subheader("Model Performance Comparison")
for _, row in results.iterrows():
    st.markdown(f"**{row['Model']}**")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("MAE", row["MAE"])

    with col2:
        st.metric("RMSE", row["RMSE"])

    with col3:
        st.metric("R²", row["R²"])

    st.divider()

st.caption(
    "MAE and RMSE measure prediction error (lower is better). "
    "R² measures the proportion of variation explained by the model "
    "(higher is better)."
)


# In[ ]:


#import sklearn packages
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

#preprocessing
preprocessor = ColumnTransformer(
    transformers=[
        ("num", SimpleImputer(strategy="median"),
         numerical_features),

        ("cat", Pipeline([
            ("imputer", SimpleImputer(
                strategy="most_frequent"
            )),
            ("encoder", OneHotEncoder(
                handle_unknown="ignore"
            ))
        ]), categorical_features)
    ]
)

#train/test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.20,
    random_state=42
)

#linear Regression
linear_model = Pipeline([
    ("preprocessor", preprocessor),
    ("model", LinearRegression())
])

linear_model.fit(X_train, y_train)

#random Forest
rf_model = Pipeline([
    ("preprocessor", preprocessor),
    ("model", RandomForestRegressor(
        n_estimators=300,
        max_depth=15,
        min_samples_leaf=5,
        random_state=42,
        n_jobs=-1
    ))
])

rf_model.fit(X_train, y_train)

#evaluate model performance
def evaluate_model(model, X_test, y_test, name):

    predictions = model.predict(X_test)

    mae = mean_absolute_error(
        y_test, predictions
    )

    rmse = np.sqrt(
        mean_squared_error(y_test, predictions)
    )

    r2 = r2_score(
        y_test, predictions
    )

    return {
        "Model": name,
        "MAE": round(mae, 3),
        "RMSE": round(rmse, 3),
        "R²": round(r2, 3)
    }


results = pd.DataFrame([
    evaluate_model(
        linear_model, X_test, y_test,
        "Linear Regression"
    ),
    evaluate_model(
        rf_model, X_test, y_test,
        "Random Forest"
    )
])

st.subheader("Model Performance Comparison")
for _, row in results.iterrows():
    st.markdown(f"**{row['Model']}**")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("MAE", row["MAE"])

    with col2:
        st.metric("RMSE", row["RMSE"])

    with col3:
        st.metric("R²", row["R²"])

    st.divider()

st.caption(
    "MAE and RMSE measure prediction error (lower is better). "
    "R² measures the proportion of variation explained by the model "
    "(higher is better)."
)


# In[ ]:


# Calculate permutation importance
from sklearn.inspection import permutation_importance

importance = permutation_importance(
    rf_model,
    X_test,
    y_test,
    n_repeats=10,
    random_state=42,
    scoring="r2",
    n_jobs=-1
)

# Create importance dataframe
importance_df = pd.DataFrame({
    "Feature": X_test.columns,
    "Importance": importance.importances_mean,
    "Std": importance.importances_std
})

# Sort by importance
importance_df = importance_df.sort_values(
    by="Importance",
    ascending=False
)

# Display top 15 features
top_features = importance_df.head(15)

print(top_features)


# In[ ]:


#plot feature importance
fig_importance = px.bar(
    top_features.sort_values("Importance", ascending=True),
    x="Importance",
    y="Feature",
    orientation="h",
    error_x="Std",
    title="Most Important Factors Associated with Restaurant Ratings",
    labels={
        "Importance": "Decrease in Model R²",
        "Feature": "Restaurant Characteristic"
    }
)

fig_importance.update_layout(
    height=650,
    autosize=True,
    font=dict(size=13),
    xaxis_title="Permutation Importance",
    yaxis_title="",
    yaxis=dict(automargin=True),
    showlegend=False
)

st.plotly_chart(
    fig_importance,
    use_container_width=True
)


# In[ ]:


#conclusions
st.subheader("Key Findings and Conclusions")
st.caption("""
Can we really judge a restaurant by its rating?
The data suggests that we shouldn’t.

Ultimately, the most meaningful insights don't come from looking at one number in isolation. They come from understanding the story behind the data.

""")

