export interface MyRating {
  stars: number;
  comment: string;
  progressAtReview: number;
  updatedAt: string;
}

export interface Review {
  id: string;
  authorName: string;
  stars: number;
  comment: string;
  progressAtReview: number;
  createdAt: string;
}

export interface RatingSummary {
  average: number;
  count: number;
  myRating: MyRating | null;
  reviews: Review[];
}
