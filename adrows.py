from WarmUp1 import User, Role, db, app



with app.app_context():

	admin_role = Role(name='Admin')
	mod_role = Role(name='Moderator')
	user_role = Role(name='User')

	db.session.add(admin_role)
	db.session.add(mod_role)
	db.session.add(user_role)

	db.session.commit()
