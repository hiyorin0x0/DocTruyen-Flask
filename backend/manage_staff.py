"""Assign staff roles to an existing account without changing its password."""
import argparse
from app import create_app,db
from app.models import User,StaffRole

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('email')
    parser.add_argument('role',choices=['admin','editor','reader'])
    args=parser.parse_args()
    with create_app().app_context():
        db.create_all()
        user=User.query.filter_by(email=args.email.strip().lower()).first()
        if not user:parser.exit(1,'Account not found. Register the account first.\n')
        row=db.session.get(StaffRole,user.id)
        if args.role=='reader':
            if row:db.session.delete(row)
        elif row:row.role=args.role
        else:db.session.add(StaffRole(user_id=user.id,role=args.role))
        db.session.commit()
        print('Assigned '+args.role+' to '+user.email+'; password unchanged.')
