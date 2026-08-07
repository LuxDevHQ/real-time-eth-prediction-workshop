from sklearn.metrics import accuracy_score,balanced_accuracy_score,precision_score,recall_score,f1_score,log_loss,confusion_matrix
def evaluate(y,pred,proba,classes):
    return {"accuracy":accuracy_score(y,pred),"balanced_accuracy":balanced_accuracy_score(y,pred),"precision_macro":precision_score(y,pred,average="macro",zero_division=0),"recall_macro":recall_score(y,pred,average="macro",zero_division=0),"f1_macro":f1_score(y,pred,average="macro",zero_division=0),"log_loss":log_loss(y,proba,labels=classes),"confusion_matrix":confusion_matrix(y,pred,labels=classes).tolist(),"class_distribution":dict(__import__('pandas').Series(y).value_counts())}

