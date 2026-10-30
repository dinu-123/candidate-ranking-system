import numpy as np

def cosine_similarity_matrix(
    candidate_embeddings: np.ndarray,
    jd_embedding: np.ndarray,
) -> np.ndarray:
    

       
                                                                               
                                                                            
    sims = candidate_embeddings @ jd_embedding        
    return np.clip(sims, 0.0, 1.0).astype(np.float32)

def score_single(candidate_embedding: np.ndarray, jd_embedding: np.ndarray) -> float:
                                                                  
    result = cosine_similarity_matrix(candidate_embedding.reshape(1, -1), jd_embedding)
    return float(result[0])
